# Video Editor Internship: Skills Assessment & Portfolio Audit

*Prepared 19 December 2026 from an audit of the AI Video Editor workspace: 18 finished exports, 13 project folders, git history from 18 Oct 2026, the reference Reels collected, and 56 session notes recording creative decisions and feedback. Job requirements checked against live Indian internship listings (Dec 2026).*

---

## 0. The one-paragraph verdict

Over roughly nine weeks (Oct–Dec 2026) you have directed **20+ finished videos**: Instagram Reels, YouTube long-form, Shorts and podcast cut-downs, in Tamil and English, across nine-plus distinct visual styles. The evidence shows **real creative direction, storytelling and quality-control judgment**, and an **advanced ability to run an AI-assisted production pipeline**. It shows **no hands-on work in any editing application** (no Premiere Pro, After Effects, DaVinci Resolve, CapCut or Final Cut project exists anywhere in the workspace). Every cut, caption, graphic, colour adjustment and mix was *implemented* by Claude in code (Python, FFmpeg, Remotion), from your direction. Almost every Indian Video Editor Intern listing tests Premiere Pro hands-on. So today you are a strong **AI Video Editor / AI content producer** candidate and a borderline **Video Editor Intern** candidate. About 30 days of focused practice in Premiere Pro (or DaVinci Resolve) closes most of that gap.

---

## 1. Audit of existing work

### What exists (finished, in `5_exports/`)

| Project | Format | Length | What it is |
|---|---|---|---|
| **2026 Rewind Ep 7: "The nights nobody sees"** | Reel 9:16 | 1:06 | Emotional talking head; Night/Day motif (clock 2:47 AM → 7:00 AM alarm → dawn), designed cards, B-roll |
| **We Are Thor** | Reel 9:16 | 1:24 | Motivational fan Reel; cold open, word-timed captions, synthesized thunder, film clips |
| **2026 Rewind Ep 6: the stranger** | Reel 9:16 | 1:51 | "Street poster print" style; cold open; trims for pace |
| **Creative Risk, Not Life Risk** (photoshoot safety) | Reel + **8:40 YouTube (1440p)** + **3 Shorts** | | Two-person interview; sensitive-topic handling, chapters, SRT, thumbnail, repurposing |
| **Talks with Yazhu, Ep 1** (kid podcast) | **21:48 YouTube** + **15:05 tight cut** + **8 Reels** with SRTs | | Long-form podcast with a child; tightening, repurposing into Reels |
| **Ride trilogy** (night bike ride) | 3 Reels | 0:54–1:17 | Split-screen selfie/road footage; clean caption style |
| **Endgame throwback** | Reel + YouTube 16:9 | 1:50 | Cinema-recorded footage made copyright-safe (blurred screen, no film audio) |
| **Doomsday day one** | Reel | 0:55 | Themed release-day Reel |
| **Doctor's appointment (Doom)** | Reel | 0:20 | Hooded-persona comedy short |
| **Morning rules** | 16:9 | 1:41 | Kid/family vlog segment |
| *(in progress)* **2026 Rewind Ep 8: "Lessons in gold"** | Reel | ~1:05 | Kintsugi theme; Gemini transcript; web-searched stock B-roll |

Earlier projects whose files were deleted but are recorded in notes: Deepavali, Ramayana, Men's Day, Dhoni, the *Koottanchoru* office-lunch YouTube series (2 parts), an office farewell vlog, a "Vibe with DEE" Trichy travel vlog, a Buffett tribute, "Eyes of Madras", a song Reel, kid maths/AI-class Reels, a Rajini-birthday podcast.

### Who did what: your decisions vs AI implementation

| Area | Your demonstrated contribution (evidence) | Implemented by AI |
|---|---|---|
| **Concept & writing** | Series formats you created: *2026 Rewind*, *Talks with Yazhu*, *Vibe with DEE*. You wrote and delivered every script in Tamil/Tanglish; you chose each story's angle. | Transcripts, translations, caption timing |
| **On-camera & shooting** | Presenter in most Reels; 4K phone recording, split-screen ride rig, cinema capture | Fixing phone stutters, HDR to SDR, mirrored footage |
| **Style direction** | You collected reference Reels (`references/`) and chose styles: rejected the busy "ashtag" look for the clean "nithin" look; rejected a "technical" navy diagram look; rejected the Highway-HUD bike look; asked for a fresh style per Rewind episode | All fonts, layouts, animation code (Remotion/PIL) |
| **Pacing & story** | "Only the interesting parts" (Yazhu 21:48 → 15:05); "plenty of unwanted things, keep the good things, put the rest in bloopers" (farewell vlog); one story per Reel; approved cold opens | Every actual cut |
| **Captions** | Caught captions **ending mid-word** (Thor); asked for plain English subtitles at the bottom without speaker names; no emojis; text off faces ("titles fall on our faces, place them at corners") | Caption rendering, timing, safe areas |
| **Audio** | Caught that the first word "Thor" was **missing in the first 2 s** and the last words were cut; noticed **audio dipping**; heard mic-handling crackle; asked for more mood music and comic sounds in vlogs, and quieter, cleaner sound in others | Mixing, ducking, noise reduction, loudness |
| **Look / colour** | Rejected dark vignette ("black shade around me"); rejected relit backgrounds and kept only a soft face light; called out "white snow" sparkle overlays | All grading and light code |
| **Ethics & rights** | Removed film/TV clips over copyright; Endgame made copyright-safe; kid videos must never hide the child's face; safety video must not blame anyone or show the accident | Implementation of those rules |
| **Delivery** | Asked for SEO titles and descriptions, Instagram captions, HQ exports | Writing, encoding, QC checks |

**Rule applied:** a technique counts as *yours* only where your decision or your catch shaped it. Where AI wrote the code and you approved the result, it counts as *direction*, not *hands-on skill*.

---

## 2. Skills assessment

Two columns, because employers test both: **judgment** (do you know what good looks like and why?) and **hands-on execution** (can you do it yourself in an editor, on deadline?).

| Skill | Judgment / direction | Hands-on (no AI) | Evidence |
|---|---|---|---|
| Short-form video editing | **Intermediate** | Not demonstrated | 15+ Reels; you consistently push for tighter cuts, strong hooks, a single story per Reel |
| Instagram Reels (strategy) | **Intermediate** | n/a | Series branding, hook on frame 0, safe-area captions, SEO captions, cover text, pinned comments |
| YouTube editing | **Beginner–Intermediate** | Not demonstrated | 21:48 podcast + 15:05 tight cut, 8:40 interview with chapters, SRT, thumbnail, Shorts from long-form |
| Cinematic editing | **Beginner** | Not demonstrated | Themed Reels (Thor, Endgame, Rewind 7); mostly static talking-head footage; no shot design or camera movement yet |
| Motion graphics | **Beginner** (strong taste) | Not demonstrated | You chose and rejected styles precisely, but every animation was coded by AI; no After Effects work |
| Transitions & VFX | **Beginner** | Not demonstrated | You favour restraint (hard cuts, no sparkles), which is good taste, but you haven't built any |
| Audio sync & sound | **Intermediate** (as reviewer) | Not demonstrated | Caught mid-word caption endings, missing first word, dips, crackle; mood-music direction |
| Colour grading | Not demonstrated | Not demonstrated | Only approved/rejected looks; no correction or grading done by you |
| **AI-assisted video production** | **Advanced** | **Advanced** | Ran a multi-tool pipeline for 2+ months: Claude Code, Whisper, Gemini transcription, Exa web search, stock sourcing, automated QC; 20+ deliverables shipped with specific, iterative feedback |
| Storytelling / scripting (Tamil-English) | **Intermediate** | **Intermediate** | Your own scripts and delivery across emotional, motivational, comedy, kids and interview formats |
| Content repurposing | **Intermediate** | n/a | Long-form → tight cut → Reels/Shorts with SRTs (Yazhu, Safety) |

---

## 3. Internship eligibility

| Role | Fit today | Why |
|---|---|---|
| **AI Video Editor (junior / intern)** | **Strong** | This is exactly what you've done: briefs → AI pipeline → QC → delivery. Note: listings still expect one professional editing app, so Premiere/Resolve basics will make this an easy yes. |
| **Short-form Content Editor (intern)** | **Moderate** | Your hooks, pacing and caption judgment fit. You'll likely get a test edit in CapCut or Premiere; today you couldn't do it by hand quickly. |
| **Social Media Video Editor (intern)** | **Moderate** | Same as above, plus a real plus: you understand Instagram strategy, captions and SEO, and can present on camera. |
| **Video Editor Intern (traditional)** | **Weak → Moderate after 30 days** | Indian listings (₹8K–15K/month) almost all require Premiere Pro, often After Effects or DaVinci. Practical test edits are common. |
| **Junior Video Editor** | **Not yet** | Usually needs 1+ year of hands-on editing app work and client work. Revisit after 3–6 months of internship. |

**Realistic opportunities now:**
- Content/creator agencies and startups that hire "AI content" or "social media" interns.
- Tamil creators and regional media (your Tamil scripting is an advantage).
- Remote short-form editing internships that accept a CapCut/AI workflow.
- Freelance Reel edits for small local businesses, to build client work.

---

## 4. Portfolio structure

**Format:** a one-page site or Notion page with 6–8 projects; each tile shows a 9:16 embed or link, a 2-line description, "My role", and "Techniques".

**Lead with these (best evidence of range):**
1. **Rewind Ep 7: The nights nobody sees.** *Emotional storytelling.* Night/Day colour motif, designed text cards, B-roll, voice levelling, frame-0 hook.
2. **Talks with Yazhu, Ep 1.** *Long-form + repurposing case study.* 21:48 → 15:05 → 8 Reels. Show the numbers.
3. **Creative Risk, Not Life Risk.** *Sensitive interview, multi-format.* 8:40 YouTube with 12 chapters + Reel + 3 Shorts + thumbnail.
4. **We Are Thor.** *Motivational / fan edit.* Cold open, word-timed captions, custom sound design.
5. **Ride trilogy.** *Clean caption style over split-screen footage.*
6. **Rewind Ep 8: Lessons in gold** (when finished). *AI-sourced B-roll + kintsugi theme.* **Save a before/after now**, because it's the only project whose raw still exists.

**Your role line (use this wording, it's accurate):**
> Concept, script, on-camera presentation and creative direction. Edited with an AI-assisted pipeline I directed (Claude Code with FFmpeg/Python/Remotion; Whisper and Gemini for transcription). I set the style, pacing and caption rules and did the quality review; the AI implemented the edit.

**Before/after:** most raws were deleted, so only Ep 8 can show a raw-vs-final split now. From now on, keep a 10-second raw excerpt of each project for the portfolio.

**Add after the 30-day plan:** 3 hand-made edits in Premiere/Resolve (one on someone else's footage), each labelled "edited by hand".

---

## 5. Skill gap analysis (ordered by what employers test first)

1. **A professional editing app, hands-on.** Premiere Pro is the most requested; DaVinci Resolve is the free alternative. *Critical.*
2. **Timeline craft:** J/L cuts, ripple/roll edits, keyboard-driven cutting, cutting on action, removing filler fast.
3. **Captions by hand:** auto-captions and correcting them, animated caption presets (CapCut/Premiere).
4. **Audio in an editor:** levels, ducking, noise reduction, music editing to the beat.
5. **Basic colour:** correction with scopes (exposure, white balance), matching two clips, applying a LUT.
6. **Basic motion graphics:** keyframes, text animation, simple After Effects or CapCut templates.
7. **Working to a brief on others' footage:** speed, file organisation, export specs.
8. **Shooting B-roll:** cutaways, angles, movement (your footage is mostly one static talking-head angle).

---

## 6. 30-day roadmap (about 1.5–2 hours a day)

**Tool choice:** Premiere Pro if you can afford it (most listings ask for it; 7-day trial, then monthly plan). Otherwise DaVinci Resolve (free) for core skills, plus CapCut for speed.

**Week 1: the editor and the timeline**
- Days 1–2: interface, project setup, import, sequence settings (9:16, 30 fps), export presets.
- Days 3–5: cut a 60-second talking head by hand: remove pauses and fillers, J/L cuts, punch-in zooms.
- Days 6–7: **re-edit Rewind Ep 7 by hand** from your own footage and compare it with the AI version. Write down what you did differently.
- *Deliverable:* 1 hand-edited Reel.

**Week 2: captions and audio**
- Auto-captions, fix errors, style a caption preset; keep captions off faces and inside safe areas.
- Audio: clean the voice, add music, duck it under the voice, sound effects on beats, hit -14 LUFS.
- *Deliverable:* 1 Reel with hand-made captions and a mix you can defend.

**Week 3: colour and motion**
- Colour: scopes, white balance, exposure, match 2 shots, one LUT look.
- Motion: keyframed zooms, a text reveal, one lower third, one transition you build yourself.
- *Deliverable:* 1 Reel with graded B-roll and 3 animated text moments.

**Week 4: work like an intern**
- Edit **2 pieces of someone else's footage** (a friend's business, a free sample-footage pack) to a written brief, in 3–4 hours each.
- Time yourself: a 30-second Reel in under 2 hours.
- Build the portfolio page; record a 60-second "how I work" screen video showing your AI pipeline *and* your hand edit.
- *Deliverable:* portfolio live + 3 hand edits + applications started.

---

## 7. Recommended next steps

1. **Today:** save a before/after of Rewind Ep 8 (raw + final) before cleaning up.
2. **Confirm your public handle.** You gave *randomlydurai*; older captions used *@duraiyoda_uraiyadal* (and *@experience_durai* on the safety video). Use one, consistently, on the resume and portfolio.
3. **Start the 30-day plan this week.** Apply to *AI Video Editor* and *Short-form / Social Media* intern roles **now** (your strongest fit), and to *Video Editor Intern* roles from week 3, once you can pass a Premiere test edit.
4. **Where:** Internshala, LinkedIn (filter "video editor intern", "reels editor", "AI video"), Instahyre, and direct DMs to Tamil creators and Chennai/Bengaluru content agencies with a 2-line pitch + portfolio link.
5. **In interviews:** lead with your judgment stories (the mid-word caption catch, the 21-to-15-minute tightening, the copyright-safe Endgame edit). Say plainly that the AI implemented the edits and you're now learning Premiere hands-on. That honesty plus a real portfolio beats a padded resume.
