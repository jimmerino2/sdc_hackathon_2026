# Prompt: Edit the Jobee demo recording into a narrated-by-captions walkthrough

You are a video editor working from the command line. Edit my raw screen recording of the Jobee app into a polished, formal, presentation-style demo walkthrough that matches the style of my reference video.

## 1. Inputs

- `RAW_VIDEO`: my unedited screen recording of Jobee (path: `<fill in>`). Browser at `localhost:5173`, full flow, one take.
- `REFERENCE_VIDEO`: a sample walkthrough in the target style (path: `<fill in>`). Copy its look, not its content.
- `MUSIC` (optional): a music file (path: `<fill in, or "none">`). If none is given, say so in your final report and render a silent-music version; do not download anything without asking me.
- Output: `jobee_demo_walkthrough.mp4` plus the files in section 8.

Use ffmpeg/ffprobe and Python (Pillow, optionally moviepy). Install what you need, and put all scripts and intermediate files in a separate working folder, not next to the source videos.

## 2. Style to replicate (derived from the reference)

The reference keeps the full screen recording as the base layer and adds **two permanent overlays**:

**A. Top-centre title card** (visible for the whole video)
- Horizontally centred, flush to the top of the frame, about 50% of frame width, auto-height for two lines.
- Dark, semi-transparent panel (approx. 80% opaque black/charcoal) with slightly rounded bottom corners and a soft shadow.
- Line 1: `Jobee · Demo walkthrough`. White, bold, sans-serif, about 3.0% of frame height.
- Line 2: the **chapter subtitle**. Amber/yellow (about `#F5B21A`, matching the Jobee mascot), regular weight, about 1.8% of frame height.
- The subtitle cross-fades (0.3 s) when the chapter changes. Line 1 never changes.

**B. Bottom step bar** (visible for the whole video)
- Full width, flush to the bottom, about 9–10% of frame height, dark semi-transparent (approx. 75% opaque black), left-aligned text with about 3% horizontal padding.
- Small line: `STEP N OF 16`. Amber, bold, uppercase, letter-spaced, about 1.8% of frame height.
- Large line: the step headline. White, bold, about 3% of frame height.
- On a step change, the text slides up ~12 px while fading out/in over 0.3 s. Do not change the bar size.

Before building anything, extract frames from `REFERENCE_VIDEO` (for example 1 frame per 2 s plus every step change) and **look at them** to measure font weight, colours, panel opacity, margins and fade timing. If anything in this spec disagrees with what you see, follow the reference. Pick a font close to the reference (Inter, Segoe UI or similar), and use one font family throughout.

Render the overlays as transparent PNG sequences or via a Pillow-generated image per state, then composite with ffmpeg. This gives better text quality than `drawtext`. Scale every size proportionally to the output resolution.

Keep the recording's framing as it is (browser chrome included), as in the reference. Do not crop it.

## 3. Chapters and steps

The video has **6 chapters** (the top subtitle) and **16 steps** (the bottom bar). The right column maps each step to the actions in my recorded flow, so you can locate them in the raw video.

| # | Chapter (top subtitle) | Step headline (bottom bar) | Recorded actions covered |
|---|---|---|---|
| 1 | Get started: tell Jobee who you are | Open Jobee and get started | Landing page (**let the load animation play out fully**), click Get started |
| 2 | (same) | Tell us your name and where you are in your career | Enter name "Marcus", choose "Fresh grad" |
| 3 | (same) | Pick your interests and see the SDGs they link to | Select interests, SDGs are shown |
| 4 | Let AI read your skills | Upload your resume | Upload the synthetic resume |
| 5 | (same) | Review the skills Jobee detected | Scroll through the scanned skills, then analyse profile, then loading screen |
| 6 | From career insight to an AI-powered project | Check how AI is changing your target roles | Pick a role, hover the SDG chips, switch AI scenarios and watch the demand % change |
| 7 | (same) | Explore demand forecasts and SDG impact | Demand chart, scroll for simulation details and the role's SDG breakdown |
| 8 | (same) | See which skills connect to which SDGs | Hover over the key skill's sub-SDGs (hold for a while) |
| 9 | Your personalised learning roadmap | Preview the skills you would learn | Continue, loading screen, "Skills I'd learn" page with breakdowns, click Next |
| 10 | (same) | Add AI skills on top of your existing ones | Roadmap loading screen, AI skills to add, enter email |
| 11 | (same) | Start your roadmap and complete your first skill | Enter roadmap, open first section/skill node and its materials, mark done |
| 12 | (same) | Work through the sub-skills | Open sub-nodes, mark them done |
| 13 | (same) | Peek ahead at locked skills | Open a later locked skill: demand forecast and materials |
| 14 | Explore roles, taxonomy and SDGs | Browse every role with AI scenario forecasts | Roles page: role breakdown with %, AI scenarios, SDG chips |
| 15 | (same) | Place a role in the eMASCO taxonomy | Open Software Developers, forecast with changing AI scenarios, About tab (eMASCO position, only for roles in the taxonomy), minor unit groups |
| 16 | (same) | See why a role fits your interests, then test what-ifs | SDG tab (why it fits, goals and sub-SDG targets, skills with sub-SDGs), then What-if simulator adding skills to Data Scientists |

If you think a step's headline is too long for one line at the bar's font size, shorten it. Never wrap to a second line. If you disagree with a grouping after seeing the footage, adjust it, keep the total close to 16, and note the change in your report.

## 4. Building the timeline

1. Run `ffprobe` on both videos (resolution, fps, duration, audio). Output at the raw video's resolution and fps, up to 1080p, 30 fps minimum.
2. Build a **storyboard** from the raw recording: detect scene changes (`ffmpeg select='gt(scene,0.1)'`), extract frames at about 1 per second, and view contact sheets. If the recording has narration or UI sounds, transcribe them (Whisper or similar) to help locate actions. Match each of the 27 recorded actions to timestamps, and save the result as `storyboard.json` (`step`, `chapter`, `start`, `end`, `notes`).
3. Cut dead time, but never cut a moment that carries information:
   - **Keep at real speed**: the landing animation, SDG chip hover, AI-scenario switching (the % changing is the point), the sub-SDG hover (hold about 3 s), mark-as-done clicks.
   - **Speed-ramp 4–8x** (with ease in/out, about 0.4 s): typing, file-picker dialogs, long loading screens, scrolling through long pages. Keep a loading screen visible for at least 1.5 s so viewers see it.
   - **Hard-cut out**: pauses where nothing moves, fumbled clicks, mis-scrolls.
4. Between steps use a quick 0.3 s cross-dissolve or a straight cut. No wipes, spins or flashy effects. Fade in from black over 0.5 s at the start and fade out to black over 0.8 s at the end.
5. Optional polish, subtle only: a soft click ripple at the cursor, and a smooth 1.15x to 1.3x zoom (ease in/out, about 0.6 s) onto small UI that matters (SDG chips, % values, sub-SDG tooltips). Return to full frame afterwards. Skip these if the recording is already clear.
6. Target length: about 3 to 4 minutes. If the cuts above land well outside this, tell me and keep the content rather than forcing the length.
7. Overlays must not hide important UI. The bar covers the bottom edge, as in the reference. If a key control is hidden behind the bar or the top card for a meaningful stretch, scale the recording down to 94% centred (keeping the same overlays) for that stretch, or flag it for me.

## 5. Audio

- Add a background music track that sounds like a **formal corporate presentation**: calm, confident, slightly uplifting; piano, soft strings or light ambient pads, about 80–100 BPM. No vocals, no heavy drums, no dramatic build-ups.
- Mix at about -22 to -18 LUFS integrated, so it sits under any narration or UI sound. Fade in over 1.5 s, fade out over 2 s at the end, and loop or trim to the video length cleanly (cut on a bar, with a crossfade).
- Keep the original recording audio only if it has useful narration. Otherwise drop it.
- Use only music I supplied or that I confirm is royalty-free. If I gave none, list 3 suggested search terms or sources for a fitting royalty-free track (for example "corporate piano ambient" on a royalty-free library) and render without music.

## 6. Quality checks (do these before declaring done)

- Extract one frame at the middle of every step and check: step number and headline are correct, the chapter subtitle matches, text is not clipped or wrapped, contrast is readable on both light and dark parts of the app.
- Check step boundaries: no frame where the number and the action disagree, and no flicker between overlay states.
- Compare a frame side by side with a frame from `REFERENCE_VIDEO` and confirm the overlays match in position, size and colour.
- Play through the transitions near the speed-ramps and loading screens for stutter or audio pops.
- Confirm the final file: H.264, AAC, `yuv420p`, `+faststart`, resolution and fps as in section 4.

## 7. Working rules

- Don't modify the original files. Don't invent UI or content that isn't in the recording. All on-screen text is exactly the strings in section 3 (plus the title card).
- If something in the recording doesn't match this flow (a missing action, a different order, an error state), don't guess. Note it in your report and make the most reasonable choice.
- Work in this order: reference analysis, storyboard, then overlay rendering, then a short **10–15 s test render** (first two steps) so the style can be checked, then the full render.

## 8. Deliverables

1. `jobee_demo_walkthrough.mp4` (final).
2. `storyboard.json` (step, chapter, source in/out times, speed factor, notes).
3. `overlay_text.json`: every chapter subtitle and step headline, in case I want to edit wording and re-render.
4. The build script (one command to re-render from the storyboard).
5. A short report: final length, what was sped up or cut, any step grouping you changed, anything hidden behind an overlay, and the music source (or the fact that none was added).
