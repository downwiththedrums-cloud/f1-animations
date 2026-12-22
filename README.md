# F1 Animations: how we make sound-system explainers

This is the shared how-to for the **F1 Animations** series: short vertical videos that show what is inside a festival sound system. You see a real rig at a real event, the cabinets turn see-through so you can see the drivers and horns, and a heat map shows where the bass and highs actually land on the dance floor. A narrator talks over one of Neil's own songs.

It covers everything: the steps in order, the rules we learned, and every program, skill and plugin we use. **Everything here is free.** No paid services, API credits or subscriptions. The AI that does the building is Claude Code, on Neil's own Claude plan.

> Made by Neil De'Leo.

---

## 1. The idea in one paragraph

Pick a rig people already love (Funktion-One, Danley, a famous stage), find the one thing about it that nobody has shown, rebuild it from the maker's own CAD files, and open the video on that surprise. Our Funktion-One Res 2 explainer took off (about 11,000 views in its first hour) for three reasons. People already love the subject. Nobody had published the inside view, so we had to rebuild it ourselves. And the shape is odd enough to stop a scroll. "We had to recreate it" is the strongest sign: it means there is no competing video.

---

## 2. The workflow, step by step

Each video moves through the same eight steps. Steps marked **GATE** wait for Neil's OK before anything else happens. A review card shows every step's state, the latest audio and stills, and **Approve** / **What should change?** buttons. Nothing renders until the gates are passed.

| # | Step | What happens | Gate |
|---|---|---|---|
| 1 | **Plan** | Real YouTube search suggestions, 10 title ideas, 2 thumbnail briefs, the first 60 seconds and the ending. | **GATE**: plan OK |
| 2 | **Research** | Who built the rig, which boxes, how many, where they stood. Facts get sorted into "measured", "from a photo", "from Neil" and "our estimate". | |
| 3 | **Script** | One line per shot, written with the "illusion of novelty" method (section 4). | |
| 4 | **Voice + music** | Kokoro TTS narration, cut to the song's bars, mixed and mastered to an mp3. | **GATE**: audio OK |
| 5 | **Models + stills** | Speakers from maker CAD, the stage from photos, heat maps from our own simulation. Each new box gets a model-vs-photo still. | **GATE**: stills OK |
| 6 | **Render** | Frame by frame in headless Chrome. Progress and preview frames show live, and there is a Stop button. | |
| 7 | **Checks** | Missing or blank frames, a contact sheet, a transcript check, the loop join, loudness. | |
| 8 | **Sent** | Phone-size mp4 and thumbnail. Afterwards, the retention graph is matched to shot times. | |

### 2.1 Plan (the first step)

- `explainer plan <slug>` pulls real YouTube autocomplete searches for the topic. A local AI model (Qwen, running free on the tower) then writes `plan.md`, which holds:
  - 10 titles;
  - 2 thumbnail briefs;
  - the first 60 seconds and the ending;
  - a suggested post date.
- The model only gets facts from the card. Anything else has to be marked **(check)**. Our first test invented a festival and a dB number, which is why that rule exists.
- The script is written only after the plan is OK'd.

### 2.2 Research

Ask in this order. Each source beats the ones below it:

1. **The person who was there.** What boxes, how many, where, and what was odd about it. Find his own phone clips first.
2. **The people who built it.** The sound company's and crew's posts, the event's photos, and DJ-set videos. A drone or wide DJ-set frame is the best ruler: we measured the Long Feng hang spacing off one, using a box of known width for scale.
3. **The maker.** Spec sheets, rigging manuals, 2D drawings and 3D CAD.
4. **Deep research for the background story.** ChatGPT and Perplexity (free accounts) gather the history, names and reference photos. Every claim is checked against a source.

Put every fact about the rig in a table in the episode's README, and mark where it came from. The script says "about" whenever a number is an estimate. Before building, agree the staging in one sentence ("two hangs of seven, subs either side of the booth, right?").

### 2.3 Maker CAD to 3D

We never draw a primitive box for a real product.

1. Download the maker's 3D DWG (Funktion-One links them on its product pages; Danley has 2D/3D zips).
2. Convert it with **ODA File Converter** (free), running headless:
   `xvfb-run -a ODAFileConverter in out ACAD2000 DXF 0 1 "*.dwg"`
3. `cad/sat_faces.py` reads the DXF's 3DSOLID/BODY entities. It turns every face into point loops, sampling the curved edges, and writes the result to JSON.
4. In the Three.js scene, `solidGeo(...)` builds the mesh from that JSON.
5. The drawing's locator feet tell you which way a box stacks. For example, the F121's feet are on its sides, so it stacks on its side.
6. Watch out for **dummy** models. Some maker solids fill in the hidden parts: they give you the outside and the horn, but not where the drivers are.

### 2.4 See-through cabinets (the "x-ray")

- Every cabinet wall uses a transparent material. The scene's `xray(k)` function fades the walls (to about 9 % opacity) and brings up glowing edge lines, so the drivers, horns and folded paths show through.
- The insides come from the best real source we can find, in this order:
  1. the maker's cutaway or X-ray render;
  2. teardown photos;
  3. forum cutaways (for example the diyAudio BC218 thread for Danley subs).
- When the insides are our best guess, the screen says **OUR GUESS**.
- Each driver lights up as it is named. Specs appear as small labels, never as the opening line.
- When a speaker is highlighted, it is highlighted as one whole model.

### 2.5 Coverage and SPL heat maps

- `research/sim_*.py` (numpy + matplotlib) simulates the field at ear height (1.6 m) over the dance floor:
  - **Tops:** each box is a source with the maker's dispersion (for example a VX90 is 90° × 13°), adding up incoherently at about 2 kHz. This shows even coverage and dead spots.
  - **Subs:** the stacks add up coherently, with real delay and polarity, at about 50 Hz. This shows the power alley down the centre and the cancelling stripes either side.
- The result is a texture laid on the floor in 3D. The scene's `setField` shader can also compute live interference from point sources.
- Show **one band at a time**: the subs alone or the tops alone, never both in one shot. Show the view from above, then from the side.
- On screen it is always labelled **OUR SIM** with its scale. Stakes are real numbers from the sim, never invented ("step 3 m over and the bass drops about 20 dB").

### 2.6 Narration: Kokoro TTS, fit to the song's bars

- **Voice:** Kokoro (kokoro-onnx, free and local), voice `bm_george`, British English. `audio/gen_voices.py` holds one line per shot.
  - Re-record only some lines with `python gen_voices.py voices l02,l05`.
  - A ` | ` in a line adds a spoken pause.
  - Spell words the way they should be said ("Long Fang"), and keep the real spelling ("Long Feng") in the captions.
- **Beat grid:** we beat-track the song with librosa (for example 112.3 BPM, so one bar is 2.137 s). Then we place the lines so that big moments land on the song's own events: a title on a break, "she got stuck" on a bass dropout, a joke on a silent bar.
- **Mix** (`audio/mix.py`):
  - Music ducks smoothly under the voice and comes back full between lines. It never drops to silence.
  - Whooshes on cuts, a boom on the title.
  - Two songs are joined on a bar, with a fade and an on-beat echo.
  - Mastered to about **-14 LUFS**.
  - `mix.py` also writes `bass.json` (the song's band levels on every frame, plus kick times), so the picture pulses with the music.
- **Audio first:** Neil approves an audio-only mp3 before any frames are spent. Every script change means new audio.

### 2.7 Captions (hard rule)

- **4 to 6 words on screen at a time**, with the spoken word highlighted, karaoke style.
- Word times come from **whisper.cpp** (large-v3-turbo, `-ml 1 -sow`), matched to the script text. Check them against frames, because the timings can drift.
- Captions sit at the bottom, one chunk at a time, with no stray single words. The narrator and dialogue look different.
- Captions always match the voice exactly.

### 2.8 Render

- The picture is `index.html` + `main.js` (Three.js). Every frame is a pure function of time, `window.renderAt(t)`, and shots are keyed to fractions of their spoken line.
- `build_timeline.py` turns the recordings and Whisper word times into shot and caption times (`timeline.json`).
- `render.mjs` (puppeteer-core) renders frames in headless Chrome, in two halves at once, at about 125 ms a frame. ffmpeg then joins them into a 1080×1920 mp4 plus a phone copy.
- `build.sh` runs it all in the right order: timeline, then mix (which writes `bass.json`), then render. Use `sh build.sh quick` for a quick test.
- Changing any spoken line moves every later shot, so it means a full re-render. Don't patch frames by hand.
- Real footage (the person's phone clips, DJ sets) is cut in with ffmpeg. DJ footage gets a smooth lock-on zoom on a face or a wild dancer.

### 2.9 Checks before anything is sent

- `check_frames.py` finds missing or blank frames. (One render once had its last third blank white.)
- Look at the whole contact sheet at full size, plus a one-frame-per-second sheet of the first 18 s.
- Run a Whisper transcript of every re-recorded line against the script. Test the last words before the loop: the voice once said "thee" there.
- **Loop check:** the first frame against the last frame, and the last 7 s plus the first 8 s should read as one sentence.
- Loudness should be about -14 LUFS.
- Say plainly what wasn't checked.

---

## 3. Retention rules (how the video must open)

These came from watching people leave our first posted video in the first seconds:

1. **Pick the thumbnail before writing the script.** Frame 1 is the thumbnail. In a loop, the last frame is too.
2. **Open on motion within the first second.** Parts fly in from outside the frame and lock together by about 1.3 s.
3. **By about 2.5 s, ask a question the video answers later**, and tease the answer ("hold that thought").
4. **Nothing lingers.** One idea per line. If the picture already shows it, cut the line in half.
5. **No dimensions, weights or "here's how it works" up front.** Specs are small labels.
6. **Something new on screen every few seconds.** The roundup at the end is fast cuts, about 1 s each.
7. **Smooth, professional camera moves** with eased dollies, orbits, crane-ups to a bird's-eye view, and whip pans. Cuts land on a beat or a word.
8. **One look all the way through.** Each episode steps slightly down one colour gradient: violet → indigo → teal → jade.
9. After posting, get the retention graph and match its dips to the shot times in `timeline.json`.

## 4. Writing the script: the illusion of novelty

The topic doesn't need to be exciting. It needs to *feel new*.

1. **Write the boring version first**, in one line, so you know what not to open with ("the F221 is a horn-loaded sub").
2. **New reveal by about 2.5 s:** one fact a beginner hasn't heard about a box they've seen ("neither driver points at you").
3. **Contrast:** what they'd assume, then the flip.
4. **Stakes** as a real number on screen: what goes wrong without it.
5. **Bullseye proof:** the maker's spec sheet, the drawing, or the person's own footage, on screen as a small source card.

End on a surprise.

---

## 5. Tools, skills and plugins (all free)

### Programs

| Tool | Job |
|---|---|
| **Claude Code** | The AI agent that does the building, research, scripts and code |
| **Three.js** | The 3D scene: speakers, stage, crowd, heat-map floor |
| **Node.js + puppeteer-core + headless Chrome** | Renders the frames |
| **ffmpeg** (8.1 static, plus Ubuntu's build with VAAPI for GPU encoding) | Cutting, joining, encoding, loudness |
| **ODA File Converter** | Maker DWG → DXF |
| **Python: numpy, matplotlib, librosa** | CAD parser, SPL simulation, beat tracking, mixing |
| **Kokoro TTS (kokoro-onnx)** | Narration voice |
| **whisper.cpp** (large-v3-turbo, Vulkan GPU build) | Word timings for captions, transcript checks |
| **yt-dlp** | Grab songs and reference clips |
| **Local LLM (Qwen, llama.cpp)** | Plan drafts, free and on our own machine |
| **ChatGPT / Perplexity (free accounts)** | Deep research and reference images |
| **Blender** (optional) | Heavier model work |

### Claude Code skills

| Skill | Job |
|---|---|
| `threejs-*` (13 skills, CloudAI-X/threejs-skills) | Current Three.js knowledge for 3D scenes and animation |
| `ffmpeg-skill` (kajisho5) | 40+ local FFmpeg tools: trim, reframe, captions, exports |
| `shorts` (claude-shorts) | Long video → vertical shorts with animated captions |
| `hyperframes` (HeyGen HyperFrames, free core, telemetry off) | Videos and motion graphics built from HTML, such as an animated map intro |
| Motion skills (iart-ai/motion-skills) | Kinetic type, lower thirds, explainer graphics |
| Remotion skills (official) | Videos in React code (free for small teams) |
| `ghost-editor` | Talking-head take → finished reel (for the promo side) |
| `funktion-one-explainers` (our own) | Plan first, script only after the OK, end on a surprise |

Reading list: zhuyansen/awesome-claude-video-skills.

**Left out because they need paid services:** ElevenLabs, HeyGen cloud, fal, Kling, OpenMontage, video-use, paid Remotion licences.

### Optional extras

- **galleon-sfx**: free CC0 sound effects (risers, hits, glitches) for a separate SFX version. The plain version stays the default.
- **Lock-on zoom** (`lock.py`): tracks a face or dancer smoothly in DJ footage.

---

## 6. Hardware

- **The tower:** Ubuntu, AMD Radeon 7800 XT. It runs the voices, Whisper, the local AI, GPU encoding and most renders. Heavy jobs wait their turn in one queue, so the machine is never overloaded.
- **A Windows laptop:** builds, second-half renders and file prep.
- No cloud GPUs.

---

## 7. House rules

- **Free tools only.** No paid keys, credits or subscriptions.
- **Models only from maker CAD and real photos.** Never guess hardware. Identify every box from the footage itself, using its front pattern and its width-to-height ratio against a box of known size. People's first name for a box can be wrong.
- **Say what's a guess.** Mark it on screen as OUR GUESS or OUR SIM, and say "about" in the voice.
- **Credit the people.** Tag the sound company, the builders, the DJs and whoever shot the footage.
- **Gates:** plan → audio → stills → render. No full render before the OKs.
- **Change only what was asked for** once a cut is liked. Keep the notes numbered and tick them off.

---

## 8. In progress

| Episode | Rig | State |
|---|---|---|
| **Long Feng**: the Burning Man 2026 dragon stage | Funktion-One Vero VX90 hangs, Evo 2 fills, V124/V132 subs | **In progress.** v9 final render done (4:05). Waiting on Neil's OK to post. |
| **Texas Eclipse Moon Stage**: the Danley rig | Danley J3-94 tops, BC subs | **In progress, on hold.** V2 preview built; the speaker insides and layout are still being checked. |

The page shows previews and stills of both.

## 9. Neil's original songs

`music/neil-deleo-original-songs.zip` holds Neil's own tracks, the only music used in these videos. They are his. Please ask before using them in anything that is posted.
