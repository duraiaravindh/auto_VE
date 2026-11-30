# STYLE.md: Namma Kadhai Reels

Status: approved standard, adapted to each story.
Standard example: `5_exports/deepavali-v1.mp4`. It replaces the older v12 look.
References studied: reel1, reel2, reel4, reel5. Use them for style only; never re-upload them.

## How this style works
The **core** keeps every Reel recognisably Namma Kadhai. The **story layer** changes with each story, so the Reels don't all feel the same.

| Stays the same (core) | Changes with the story |
|---|---|
| Subtitle font and yellow Anton for "NAMMA KADHAI" | Headline fonts, colours and subtitle tint, chosen by mood |
| Clear, readable text | Which words become headlines |
| Your words only, never rewritten | Pictures and layouts for each line |
| Voice first, -14 LUFS | Accent colour, if the story calls for it |
| A strong first second | Drawn effects, such as sparks for Deepavali |
| One quiet moment on your face | Pace, and where the quiet moment falls |
| Comment question and sign-off | Music mood and sound effects |

## For each new story
1. Read the story and find its hook, its turn and its payoff.
2. Pick a mood from the guide below, or suggest a new one if none fits.
3. Show a short plan: mood, picture for each line, headlines, quiet moment and anything new.
4. Make a preview. Render a final only after your approval.
5. If a new idea gets approved, add it to the log at the end of this file.

## Story guide
These are starting points, not fixed rules. Only Festival and memory has been tested in a finished Reel.

| Story type | Pace | Visual feel | Quiet moment | Sound |
|---|---|---|---|---|
| Festival and memory | Fast, about 2 s per picture, then slowing | Warm B-roll, collage recap, drawn sparks | When joy turns to loss | Warm music with hits on big words |
| Friendship and relationships | Medium, about 3 s | More of your face, framed photos, handwritten words | The line that hits hardest | Soft music with few effects |
| Struggle and comeback | Slow start, faster at the comeback | Colour drained at first, returning at the turn | Just before the comeback | Sparse music that builds |
| Lesson or advice | Crisp, about 2-3 s | Grid paper, cream cards, numbered points | Before the main lesson | Light music with clean whooshes |
| Funny story | Quick, timed to the punchlines | Big reaction words and punch-in zooms | Short pause before the punchline | Playful effects, used on the jokes |

## Format
- 1080x1920 vertical, 30 fps, H.264 and AAC, yuv420p with BT.709 colour
- Loudness about -14 LUFS, true peak at or under -0.9 dB
- Keep each Reel only as long as its story needs

## Words on screen
- Use your SRT word for word. Never translate, correct or rewrite the Tanglish.
- If there is no SRT, transcribe a draft and list any uncertain lines for you to check.
- Headlines and handwritten words must come from what you actually say. The only exceptions are text you specifically approve.

## Subtitles
- Crimson Text, size 56, at most 2 lines
- Gold `#F7D94C` with a tight dark shadow over video
- Dark ink `#2A2112` on grid paper and cream cards
- Inside Instagram's safe area: ends at about y 1440 and stays left of x 960
- Sits under the frame on grid paper, and on a dark strip at the seam in split screen
- Short phrases, timed to real voice gaps

## Headlines
- Font, colour and entrance follow the mood of each moment (see below)
- Starts at about y 214, with margins kept clear of the frame edges
- Clear of your head, so shots with a headline stay near 100% zoom
- Pick the words that carry the feeling, not every line
- Check contrast at phone size; add a darker edge if the picture behind is bright

## Mood type
| Mood | Headline font | Colour | Entrance | Subtitle tint |
|---|---|---|---|---|
| Divine, sacred | Cinzel | Cream-to-gold gradient, dark edge | Slow rise | Soft gold |
| Old memories | Alfa Slab One | Cream with a retro orange shadow | Pop | Warm cream |
| Silence, stillness | Cormorant, widely spaced | Ivory | Slow fade | Ivory |
| Modern, big, technology | Montserrat ExtraBold | White with a blue glow | Pop | Cool white |
| Shock, peak moment | Anton | Yellow-to-orange fire gradient | Pop | Warm yellow |
| Emotional question | Playfair Display italic | Deep maroon on cream | Pop | Dark ink |
| Your brand | Anton | Yellow `#F5C533` | Pop | Gold |

Sacramento and Kaushan Script suit short handwritten lines above a headline. Add a new mood when a story needs one.

## Layouts
Mix these so the picture keeps changing:
- **Your face:** full frame, with a quick settle on the cut
- **Full-screen B-roll:** slow push in or out, darkened behind the text
- **Grid paper:** white-framed picture that lands with a slight tilt, with another photo behind it
- **Split screen:** picture above, your face below
- **Collage:** tilted wall of story moments for a recap
- **Cream card:** stacked capitals for the comment question or a big statement

## Motion and transitions
- Mostly hard cuts, with a warm light sweep at big story changes
- Drawn effects only when they suit the story
- Zoom never above 120%

## Quiet moment
- Choose one for each story: your face, subtitles only, no headlines, B-roll or sound effects
- Keep its natural pauses
- Tighten other pauses over about 0.35 s

## B-roll
- Your face is the hero. Use no B-roll faces that resemble a real person, especially adults in close-up
- Match each clip to the line being spoken
- Keep family visuals to 2-3 shots, and reuse one consistent family shot rather than changing faces
- Prefer faceless visuals: backs of heads, objects and places
- Remove the clip's own audio; your voice continues over every clip
- Use only clips you own or may use, and check whether AI-generated clips need a label

## Sound
- Voice first, with linear loudness correction
- Music about 15 dB below the voice, dropping further in the quiet moment
- Whooshes on big layout changes, hits on key words, faint air on smaller changes
- Use generated music or a track you may use

## Look
- Check each raw clip's colour first. HDR (HLG) footage must be converted to BT.709 before any grade, or skin and posters wash out
- Contrast 1.12, saturation 1.08, gamma 1.04, warmth 0.04, with a centred vignette and no grain
- Poster wall darkened up to 42%
- Flip the footage if it was recorded mirrored

## Output
- Show previews before a full render
- Run full QC, then save the final to `5_exports/`
- Never overwrite raw footage or earlier exports

## Additional styles
Ready to use, all off by default. Pick them per story to suit its theme. Story-wide options go in `stories/<name>/style.json`; per-moment options go on a beat in `beats.json`. All drawn in code, so nothing is copied from a reference.

| Style | From | Switch on | Suits |
|---|---|---|---|
| **One-word captions:** one bold white word at a time (Poppins Black) | Video-868 | `"captions": "word"` in style.json, or on one beat | Fast, punchy, modern or explainer stories |
| **Scribble captions:** words stack inside a hand-drawn loop, the key word bigger in the accent colour | Video-97320 | `"captions": "scribble"`; pick key words with `"keys": [...]` | Playful, money, tips and list stories |
| **Stacked hook title:** lines shrinking down, accent dot, drops in with motion blur | Video-868 | `"stack": ["line", "line"]` on a beat (spoken words only) | Opening hooks |
| **Doodle icons:** white and accent line icons that draw on (tin, rupee, calendar, bag, cracker, notebook, bulb, eye, heart, comment, clock, tv, gift, person) | Video-97320 | `"icon": "tin"` on a beat | Next to scribble captions, or alone on face shots |
| **Torn paper reveal:** the screen rips open into the next shot | Video-97320 | `"tear": true` on a beat | Big turns in the story |
| **Wavy music player:** an original player card that floats on a slow wave and swells on the beat | Discussed 2026-11-10 | `"player": {"from": s, "to": s, "title": "...", "artist": "Namma Kadhai", "beat": true, "y": 300}` in style.json | Openings or end cards; keep it clear of text cards |

- Captions change everywhere at once when set in style.json; a beat can override with its own `"captions"`.
- Accent colour: `"accent"` in style.json (default orange `#FF7A1A`); stacked title dot: `"dot"` (default yellow).
- Word timing is shared by word length inside each subtitle line (about ±0.15 s). Check sync in every preview.
- One-word and scribble captions replace the normal subtitle line; don't use them together with many headline cards on the same beat.
- Not built yet: **big word behind you** (Video-97320). It needs a cut-out of you on every frame, which needs a free model (rembg) installed with your OK.

## Ideas not used yet
Seen in the references. Use your own images and B-roll, and suggest these when a story suits them.

- Big number cards for list-style stories (reel2, reel4)
- Highlight line through a caption word (reel4)
- Phone-screen mockup for chats and messages (reel1)
- Rounded video box with a label (reel2, reel4)
- Self-drawing lines or charts (reel2, reel5)

## Style log
Approved additions from each story.

| Reel | What it added |
|---|---|
| Deepavali (`deepavali-v1`) | Became the standard: fireworks cold open, drawn gold sparks, collage recap, colour draining on the emotional turn, split screen with subtitles on the seam |
| Ramayana (`ramayana-v2`) | Old-TV look for the past, fly-through from TV to theatre, one picture splitting into old and new, gold dust, soft original flute and tanpura music, a held pause before a key word, the end card's clean sign-off line |
| Ramayana (`ramayana5-v1`) | Warm AI illustrations only, no film or TV footage, every shot full screen (no split screens), one warm amber tone with off-tone shots warmed to match, text cards of at most 3 words, a soft fading subtitle strip on face shots, an inserted pause shown as a held frame with a slow push, end card with only the sign-off line, cover with face and big text |
| Diwali chittu (`chittu-v1`) | First Reel with the additional styles: one-word captions throughout, stacked hook title, scribble captions with doodle icons on the money lines (above the head on face shots), torn paper into the shopping section; text kept out of the measured face zone; click removal for mic crackle. The wavy player card was tried and left out as off-topic |
| Andha Innoru Glass Juice (`juice-v1`) | First Sila Nerangalil Sila Manidhargal episode: English on-screen subtitles timed to the Tamil audio (`"translation"` in style.json), soft italic cards in English, episode card after the hook, quiet moment on the face, cropping in on a clip to keep a lookalike face out (`"zoom"` + `"origin"` on a beat) |
| Vaazhkai Ennum Kannaadi Jaadi (`jar-v1`) | Jar of Life blueprint: hook push-in (100→114%) with a sub-bass hit and a 0.5 s music cut; B-roll started on the spoken word (`"at"` on a beat, from Whisper word times) at the clip's action point; English pieces pinned to their Tamil words (`anchors.json`); two-tier Montserrat captions with amber key words (`"captions": "keyword"`); new sounds thud, pour, tick, brake, riser, subdrop; music cuts (`music_cuts`); tension mood with tremor; split face/B-roll grade; clip speed (`"speed"`) |
