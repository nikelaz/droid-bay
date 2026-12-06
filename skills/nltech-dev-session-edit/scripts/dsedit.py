#!/usr/bin/env python3
"""Dev-session video edit pipeline for DaVinci Resolve (pure stdlib + ffmpeg).

Subcommands (all work inside WORKDIR, a scratch folder for this recording):
  features WORKDIR MEDIA         audio features (20 ms RMS in 3 bands) + meta.json
  words    WORKDIR TRANSCRIPT    Resolve transcription JSON -> words.tsv + transcript.txt
  plan     WORKDIR               speech/mute/fast segments -> plan.json, review.json
  cuts     WORKDIR CUTS.json     remove approved cuts -> plan_cut.json
  build    WORKDIR TIMELINE_NAME CLIP_NAME [PLAN]   assemble the timeline in Resolve

See ../SKILL.md for the workflow and why each rule exists.
"""
import bisect, json, os, pickle, re, subprocess, sys

FR = 0.02                  # feature frame: 20 ms
ACT = -52                  # dB: above this is "sound" (recordings are noise-gated, floor ~ -100)
BRIDGE = 2                 # merge sound runs separated by <= 40 ms
PRE, POST = 0.06, 0.10     # s of audio kept around each kept sound burst
MERGE_GAP = 0.15           # kept audio regions closer than this are joined
FAST_MIN = 2.0             # s: silences longer than this play at 200%
SPEED = 200.0
LONG_VOICED = 0.7          # s: long voiced non-word sounds get a review marker
SKIPPED_GAP = 5.0          # s: transcript hole this long may hide skipped speech
# '(Audio Playback)' is NOT here on purpose: unknown audio (a clip the
# presenter plays, a TTS readout) keeps its sound rather than being muted.
NONWORD = {'(...)', 'silence', ']'}
RESOLVE_MODULES = '/opt/resolve/Developer/Scripting/Modules'


def p(wd, name):
    return os.path.join(wd, name)


# ---------------------------------------------------------------- features
def cmd_features(wd, media):
    os.makedirs(wd, exist_ok=True)
    probe = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_type,r_frame_rate',
        '-of', 'json', media]))
    vid = next(s for s in probe['streams'] if s['codec_type'] == 'video')
    num, den = map(int, vid['r_frame_rate'].split('/'))
    fps = round(num / den, 3)
    total = float(probe['format']['duration'])
    raw = p(wd, 'audio16k.f32')
    subprocess.check_call(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', media,
                           '-map', '0:a:0', '-ac', '1', '-ar', '16000', '-f', 'f32le', raw])
    bands = {'full': 'anull', 'low': 'highpass=f=90,lowpass=f=900', 'high': 'highpass=f=2500'}
    procs = []
    for name, flt in bands.items():
        af = (f'{flt},asetnsamples=n=320:p=0,astats=metadata=1:reset=1:measure_overall=RMS_level'
              f':measure_perchannel=none,ametadata=print:file={p(wd, name + ".txt")}')
        procs.append(subprocess.Popen(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-f', 'f32le',
                                       '-ar', '16000', '-ac', '1', '-i', raw, '-af', af, '-f', 'null', '-']))
    for pr in procs:
        assert pr.wait() == 0, 'ffmpeg band analysis failed'

    def load(name):
        out = []
        for line in open(p(wd, name + '.txt')):
            if 'RMS_level' in line:
                v = line.split('=')[1].strip()
                out.append(-120.0 if 'inf' in v else float(v))
        return out
    feats = tuple(load(n) for n in bands)
    pickle.dump(feats, open(p(wd, 'feat.pkl'), 'wb'))
    json.dump({'media': media, 'fps': fps, 'total': total}, open(p(wd, 'meta.json'), 'w'))
    os.remove(raw)
    print(f'fps {fps} duration {total:.1f}s frames {len(feats[0])}')


# ---------------------------------------------------------------- words
def tc_to_frames(tc, fps):
    h, m, s, f = map(int, re.split('[:;]', tc))
    return round(((h * 60 + m) * 60 + s) * fps) + f


def cmd_words(wd, src, start_tc='00:00:00:00'):
    meta = json.load(open(p(wd, 'meta.json')))
    fps = meta['fps']
    off = tc_to_frames(start_tc, fps)
    data = json.load(open(src))
    segs = data.get('result', data)['segments']
    nw = 0
    with open(p(wd, 'words.tsv'), 'w') as w, open(p(wd, 'transcript.txt'), 'w') as t:
        for sg in segs:
            a = tc_to_frames(sg['start'], fps) - off
            b = tc_to_frames(sg['end'], fps) - off
            t.write(f'{a / fps / 60:05.2f}m [{a / fps:.1f}-{b / fps:.1f}s] {sg["text"].strip()}\n')
            for wd_ in sg.get('words') or []:
                w.write(f'{tc_to_frames(wd_["start"], fps) - off}\t{tc_to_frames(wd_["end"], fps) - off}\t'
                        f'{wd_["text"].strip()}\n')
                nw += 1
    assert nw, 'no word timings: call get_transcription with include_words=true'
    print(f'{len(segs)} segments, {nw} words')


def load_words(wd, fps):
    out = []
    for line in open(p(wd, 'words.tsv')):
        a, b, t = line.rstrip('\n').split('\t')
        out.append((int(a) / fps, int(b) / fps, t))
    return out


# ---------------------------------------------------------------- plan
def segments_from_regions(fr, end, fps):
    segs, cur = [], 0
    for s, e in fr:
        if s > cur:
            segs.append(['fast' if s - cur > FAST_MIN * fps else 'mute', cur, s])
        segs.append(['speech', s, e])
        cur = e
    if cur < end:
        segs.append(['fast' if end - cur > FAST_MIN * fps else 'mute', cur, end])
    return segs


def cmd_plan(wd):
    meta = json.load(open(p(wd, 'meta.json')))
    fps, total = meta['fps'], meta['total']
    full, low, high = pickle.load(open(p(wd, 'feat.pkl'), 'rb'))
    n = len(full)
    words = [w for w in load_words(wd, fps) if w[2] not in NONWORD]
    covered = [False] * n
    for a, b, _ in words:
        for k in range(int(a / FR), min(n, int(b / FR) + 1)):
            covered[k] = True
    wstarts = [a for a, _, _ in words]

    def transcript_hole(s):
        i = bisect.bisect_left(wstarts, s * FR)
        prev_end = words[i - 1][1] if i > 0 else 0
        nxt = words[i][0] if i < len(words) else total
        return nxt - prev_end

    def voiced(s, e):
        return sum(1 for k in range(s, e) if low[k] > -45 and low[k] - high[k] > 3)

    runs, i = [], 0
    while i < n:
        if full[i] > ACT:
            j = i
            while j < n and full[j] > ACT:
                j += 1
            if runs and i - runs[-1][1] <= BRIDGE:
                runs[-1][1] = j
            else:
                runs.append([i, j])
            i = j
        else:
            i += 1

    kept, muted, review = [], 0, []
    for s, e in runs:
        if any(covered[s:e]):
            kept.append((s, e))           # whole burst: never clip a word's onset/tail
            continue
        if (e - s) * FR >= LONG_VOICED and voiced(s, e) >= 10:
            if transcript_hole(s) >= SKIPPED_GAP:
                kept.append((s, e)); review.append((s * FR, e * FR, 'kept'))
                continue
            review.append((s * FR, e * FR, 'muted'))
        muted += 1
    kept.sort()

    regions = []
    for s, e in kept:
        a, b = max(0, s * FR - PRE), min(total, e * FR + POST)
        if regions and a - regions[-1][1] < MERGE_GAP:
            regions[-1][1] = max(regions[-1][1], b)
        else:
            regions.append([a, b])
    end = int(total * fps)
    fr = []
    for a, b in regions:                   # snap outward to frames
        s, e = int(a * fps), min(int(-(-b * fps // 1)), end)
        if fr and s <= fr[-1][1]:
            fr[-1][1] = max(fr[-1][1], e)
        else:
            fr.append([s, e])
    segs = segments_from_regions(fr, end, fps)
    json.dump({'segments': segs, 'after_cut': []}, open(p(wd, 'plan.json'), 'w'))
    json.dump(review, open(p(wd, 'review.json'), 'w'))
    summarize(segs, fps, total)
    print(f'sound bursts kept {len(kept)}, muted (no word on them) {muted}, review markers {len(review)}')


def summarize(segs, fps, total=None):
    from collections import Counter
    cnt, dur = Counter(), Counter()
    for k, s, e in segs:
        cnt[k] += 1; dur[k] += (e - s) / fps
    final = sum(rec_len(k, s, e) for k, s, e in segs) / fps
    print('segments', len(segs), dict(cnt), {k: round(v) for k, v in dur.items()})
    print(f'final length {final / 60:.1f} min' + (f' (raw {total / 60:.1f})' if total else ''))


def rec_len(kind, s, e):
    return (e - s) // 2 if kind == 'fast' else e - s


# ---------------------------------------------------------------- cuts
def cmd_cuts(wd, cuts_file):
    """cuts_file: [[start_s, end_s, "reason"], ...] in raw source seconds."""
    meta = json.load(open(p(wd, 'meta.json')))
    fps = meta['fps']
    full, _, _ = pickle.load(open(p(wd, 'feat.pkl'), 'rb'))

    def snap(t):                          # quietest 20 ms frame within +-0.2 s
        if t <= 0:
            return 0
        i0 = int(t / FR)
        best = min(range(max(0, i0 - 10), min(len(full), i0 + 11)), key=lambda i: full[i])
        assert full[best] < -50, f'cut edge {t}s is not quiet ({full[best]:.1f} dB): move it off the word'
        return round(best * FR * fps)

    cuts = [(snap(a), snap(b), why) for a, b, why in json.load(open(cuts_file))]
    segs = json.load(open(p(wd, 'plan.json')))['segments']
    out = []
    for kind, s, e in segs:
        pieces = [(s, e)]
        for a, b, _ in cuts:
            nxt = []
            for ps, pe in pieces:
                if pe <= a or ps >= b:
                    nxt.append((ps, pe))
                else:
                    if ps < a: nxt.append((ps, a))
                    if pe > b: nxt.append((b, pe))
            pieces = nxt
        for ps, pe in pieces:
            if pe - ps >= 4 or kind == 'speech':
                out.append([kind, ps, pe])
    for sg in out:                         # trimmed fast piece too short to speed up
        if sg[0] == 'fast' and sg[2] - sg[1] <= FAST_MIN * fps:
            sg[0] = 'mute'
    after_cut = [i for i in range(1, len(out)) if out[i][1] != out[i - 1][2]]
    json.dump({'segments': out, 'after_cut': after_cut}, open(p(wd, 'plan_cut.json'), 'w'))
    print('cuts (snapped):', [(round(a / fps, 2), round(b / fps, 2), w) for a, b, w in cuts])
    print(f'cut points {len(after_cut)}, source removed {sum(b - a for a, b, _ in cuts) / fps:.1f}s')
    summarize(out, fps)


# ---------------------------------------------------------------- build
def find_clip(folder, name):
    for c in folder.GetClipList() or []:
        if c.GetName() == name:
            return c
    for sub in folder.GetSubFolderList() or []:
        c = find_clip(sub, name)
        if c:
            return c
    return None


def cmd_build(wd, tl_name, clip_name, plan_name='plan_cut.json'):
    sys.path.append(RESOLVE_MODULES)
    import DaVinciResolveScript as dvr
    plan = json.load(open(p(wd, plan_name)))
    segs, after_cut = plan['segments'], plan['after_cut']
    resolve = dvr.scriptapp('Resolve')
    pm = resolve.GetProjectManager()
    project = pm.GetCurrentProject()
    pool = project.GetMediaPool()
    clip = find_clip(pool.GetRootFolder(), clip_name)
    assert clip, f'clip {clip_name!r} not in media pool'
    for i in range(1, project.GetTimelineCount() + 1):
        assert project.GetTimelineByIndex(i).GetName() != tl_name, 'timeline exists: pick a new version name'
    tl = pool.CreateEmptyTimeline(tl_name)
    assert tl, 'timeline create failed'
    project.SetCurrentTimeline(tl)
    t0 = tl.GetStartFrame()

    rec, pos = [], 0
    for kind, s, e in segs:
        rec.append(pos)
        pos += rec_len(kind, s, e)

    # Fast clips one by one. endFrame is EXCLUSIVE. SetSpeed without ripple
    # keeps the record length and reads 2x source, so append HALF the range.
    for (kind, s, e), r in zip(segs, rec):
        if kind != 'fast':
            continue
        half = (e - s) // 2
        items = pool.AppendToTimeline([{'mediaPoolItem': clip, 'startFrame': s, 'endFrame': s + half,
                                         'recordFrame': t0 + r, 'trackIndex': 1, 'mediaType': 1}])
        assert items and items[0], f'append failed for fast {s}-{e}'
        assert items[0].SetSpeed({'Percentage': SPEED, 'RippleTimeline': False}), f'SetSpeed failed {s}-{e}'

    infos = []
    for (kind, s, e), r in zip(segs, rec):
        if kind == 'fast':
            continue
        base = {'mediaPoolItem': clip, 'startFrame': s, 'endFrame': e, 'recordFrame': t0 + r, 'trackIndex': 1}
        infos.append(dict(base, mediaType=1))
        if kind == 'speech':               # muting = no audio clip (Volume writes are ignored by the API)
            infos.append(dict(base, mediaType=2))
    items = pool.AppendToTimeline(infos)
    print('batch appended', len([i for i in items if i]), 'of', len(infos))

    # Verify (GetEnd / GetSourceEndFrame are exclusive)
    vs = sorted(tl.GetItemListInTrack('video', 1), key=lambda i: i.GetStart())
    au = tl.GetItemListInTrack('audio', 1)
    n_speech = sum(1 for k, *_ in segs if k == 'speech')
    bad = 0
    for (kind, s, e), r, it in zip(segs, rec, vs):
        if (it.GetStart() - t0 != r or it.GetDuration() != rec_len(kind, s, e)
                or abs(it.GetSourceStartFrame() - s) > 1 or abs(it.GetSourceEndFrame() - e) > 1):
            bad += 1
            if bad <= 5:
                print('MISMATCH', kind, s, e, r, it.GetStart() - t0, it.GetDuration())
    gaps = sum(1 for a, b in zip(vs, vs[1:]) if b.GetStart() != a.GetEnd())
    print(f'V1 {len(vs)}/{len(segs)} A1 {len(au)}/{n_speech} length {tl.GetEndFrame() - t0}/{pos} '
          f'mismatches {bad} gaps {gaps}')

    # Dissolves at editorial cuts + short audio fades
    cut_recs = {t0 + rec[i] for i in after_cut}
    tr = sum(bool(vs[i].AddTransition({'type': 'Cross Dissolve', 'category': 'simple', 'position': 'start',
                                       'alignment': 'center', 'duration': 12})) for i in after_cut)
    fades = 0
    for it in au:
        fi = 3 if it.GetStart() in cut_recs else 0
        fo = 3 if it.GetEnd() in cut_recs else 0
        if fi or fo:
            if it.GetDuration() <= 6:      # sliver at a cut edge: drop it
                tl.DeleteClips([it], False)
            else:
                fades += bool(it.SetFades({'FadeIn': fi, 'FadeOut': fo}))
    print(f'dissolves {tr}/{len(after_cut)}, audio fades {fades}')

    # Review markers
    mk = 0
    rv = p(wd, 'review.json')
    fps = json.load(open(p(wd, 'meta.json')))['fps']
    for s_sec, _, why in (json.load(open(rv)) if os.path.exists(rv) else []):
        f = int(s_sec * fps)
        for (kind, s, e), r in zip(segs, rec):
            if s <= f < e:
                off = (f - s) // 2 if kind == 'fast' else f - s
                note = ('Audio KEPT: loud voiced sound with no transcribed words, maybe skipped speech. '
                        'Delete the audio clip if it is an um.' if why == 'kept' else
                        'Audio MUTED: long voiced sound with no transcribed words (um?). Restore if it was a word.')
                mk += bool(tl.AddMarker(r + off, 'Yellow' if why == 'kept' else 'Cyan', 'Check: ' + why, note, 1))
                break
    print('review markers', mk)
    print('saved', pm.SaveProject())


if __name__ == '__main__':
    cmd, args = sys.argv[1], sys.argv[2:]
    {'features': cmd_features, 'words': cmd_words, 'plan': cmd_plan, 'cuts': cmd_cuts,
     'build': cmd_build}[cmd](*args)
