---
name: nltech-dev-session-edit
description: Edit an nltech dev-session screen recording in DaVinci Resolve. Mutes breaths, ums and other non-speech sounds, speeds up long silent stretches to 200%, and cuts obvious mistakes such as false starts, retakes, detours and waits on LLMs, asking the user about each cut. Use when the user wants a raw dev-session or coding recording edited, tightened or cleaned up in Resolve.
---

# nltech Dev Session Edit

Turn a raw dev-session screen recording into an edited DaVinci Resolve timeline:

- **Speech:** normal speed, audio kept.
- **Breaths, ums, uhs, clicks and other sounds between words:** audio muted, video at normal speed.
- **Silences longer than 2 seconds:** sped up to 200%, no audio.
- **Obvious mistakes:** cut with a short cross-dissolve, but only the ones the user approves one by one.

Never cut a word. When in doubt, keep the audio and put a marker on it.

Needs the DaVinci Resolve MCP server and Resolve **Studio** with external scripting. The helper script is `scripts/dsedit.py` in this skill's directory (resolve the symlink if needed). It uses only the Python standard library and ffmpeg, so it needs no pip packages and works offline.

## Workflow

Keep intermediate files in a scratch work directory (WORKDIR), one per recording. Never put them in the media folder.

1. **Find the recording.** It is usually in `Media/` in the session folder. Check it with `ffprobe` (frame rate, resolution, duration).
2. **Create the project.** Call `project_manager safe_project_create` with `allow_non_mcp_name: true`, named after the session folder. Then call `safe_set_project_settings` with **`restore: false`**: without it, the call reverts itself. Set `timelineFrameRate`, `timelinePlaybackFrameRate` and the resolution to match the recording **before** you create any timeline.
3. **Import the clip** with `media_pool safe_import_media`. Note its clip id and name.
4. **Start the transcription** with `media_pool_item transcribe_audio` (`background: true`). It runs asynchronously inside Resolve, and the job reports "done" immediately. While it runs:
   `python3 dsedit.py features WORKDIR MEDIA` (about 30 s for an hour of audio).
5. **Get the word timings.** Poll `media_pool_item get_transcription` with `include_words: true` until `has_transcription` is true. This takes a few minutes. The result is too big for the context, so the tool saves it to a file. Pass that file to:
   `python3 dsedit.py words WORKDIR <saved-result-file> [clip start TC]`
   Pass the clip's start timecode if it is not `00:00:00:00` (check the clip property `Start TC`).
6. **Build the audio plan:** `python3 dsedit.py plan WORKDIR`. It writes `plan.json` and `review.json` and prints the segment counts and the final length.
7. **Find cut candidates.** Read `WORKDIR/transcript.txt` **in full** and look for:
   - False starts and restarted intros ("Hi everyone… Hi everyone!").
   - Sentences said twice in a row, and restarts ("Actually, if it fails here…").
   - Detours that do not belong in the video: tool or editor config fixes, installing tools, "let me restart it and see where we were".
   - Long waits on LLMs or builds, where there is a long `(...)` or `(Audio Playback)` and a remark like "So I chatted a bit with the LLM…".
   - Runs of the same thing repeated, such as building and running an old version.

   Before you call something a retake, check it in `words.tsv`. The transcriber sometimes repeats a phrase with **identical timestamps**: that phrase was said once, so it is not a retake.

   Do not propose cutting real content just because it is quiet or slow. Intro context, such as which OS the session is on, stays unless the user asks to cut it.
8. **Ask the user about each candidate.** Use AskUserQuestion with multiSelect, at most 4 questions per call. For each candidate, give the raw time, what is said (quoted) and why it is a candidate. Cut only what the user approves.
9. **Set the cut boundaries.** For each approved cut, take the boundaries from `words.tsv`: start just after the last kept word ends, and end just before the next kept word starts. Write them to `WORKDIR/cuts.json` as `[[start_s, end_s, "reason"], …]` in raw source seconds. Then run:
   `python3 dsedit.py cuts WORKDIR WORKDIR/cuts.json`
   It moves each edge to the nearest quiet frame and refuses any edge that lands on sound. If it refuses, move the boundary off the word.
10. **Build the timeline:** `python3 dsedit.py build WORKDIR "<Session> - Edit vN" "<clip name>"`. Each build creates a **new versioned timeline**. Never overwrite one: the user may have changed it by hand. The build places all clips, retimes the fast ones, adds 12-frame cross-dissolves and 3-frame audio fades at the cuts, adds the review markers and saves the project. Check its printout: mismatches 0, gaps 0, and clip counts equal to the expected counts.
11. **Verify independently** with `timeline detect_gaps_overlaps` (`min_gap: 1`). Gaps must be 0. Each dissolve shows up as two 6-frame overlaps, which is expected.
12. **Report to the user:** the final length, the cuts made (raw times), how many sounds were muted, and the markers:
    - **Yellow:** audio kept. A loud voiced sound with no transcribed words, inside a long transcript gap. It may be quiet speech the transcriber skipped.
    - **Cyan:** audio muted. A long um-like sound between words.

    Also say what the edit cannot catch: an um glued directly onto a word, with no pause, stays audible.

## Rules the script encodes, and why

- **Muting means no audio clip.** Resolve ignores `Volume` writes made through the scripting API. A muted span is a span with no clip on A1.
- **A sound counts as speech only if a transcribed word overlaps it.** The transcriber leaves out fillers (they appear as `(...)`), so sound with no word on it is a breath, um or noise. When a word is present, the whole sound burst is kept, so the word's start and end are never clipped even if the word timing is slightly off.
- **End frames are exclusive.** `AppendToTimeline` `endFrame`, `GetEnd()` and `GetSourceEndFrame()` all point one past the last frame. Treating them as inclusive leaves a 1-frame black gap at every join.
- **Speed changes keep the record length.** `SetSpeed` without ripple keeps the clip's length on the timeline and reads twice as much source. So append **half** the source range, then set 200%.
- **Fast clips go one at a time.** Each fast clip is appended and retimed before the next one, because at 100% it would overlap later material. The normal-speed clips then go in one batch.
- **Thresholds:** sound is anything above -52 dB (dev-session audio is noise-gated, with a floor near -100 dB). Audio is padded 60 ms before and 100 ms after each kept sound, and kept regions less than 150 ms apart are joined. Silences of 2 s or more are sped up. To change a threshold, edit the constants at the top of `dsedit.py`.
- **Resolve's scripting module** is at `/opt/resolve/Developer/Scripting/Modules`. Bulk work goes through `dsedit.py build`, not through hundreds of MCP calls.

## When the user asks for changes

- **Revert or adjust a cut:** edit `cuts.json`, rerun `cuts` and `build` with a new version name, and tell the user which older version they can delete.
- **Different speed-up threshold or speed:** change `FAST_MIN` or `SPEED`, then rerun `plan`, `cuts` and `build`.
- **Times in raw vs edited video:** every time you give the user is in the raw recording unless you say otherwise. Edited times can be derived from the plan's record positions.
