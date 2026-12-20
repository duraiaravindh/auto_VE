"""rewind8 timing, in SOURCE seconds of the raw take (VID_20261218_133936_648_bsl.mp4, 62.65 s).
Text: Gemini 3.8 Flash transcript (3_subtitles/..._gemini.txt), English lines kept close to his words.
Times: faster-whisper word anchors (4_previews/rewind8-v1/work/words.json), e.g. Welcome 7.08, relationship 36.02,
friendship 36.90, money 37.96, career 38.62, happiness 40.50, memories 42.30, life lesson 45.06, honestly 47.12,
hurt 53.72, forget 55.06, next time 56.16, think twice 58.90-59.58, avoid 61.40.
"""
START, END = 0.0, 62.6

SERIES = (7.08, 10.15)
MUSIC_SWITCH = 55.6
ENDCARD_TEXT = ("Listen before life *teaches* you.", "2026 REWIND  ·  EPISODE 08")

# chapter pill at the top: (start, number, word)
LESSONS = [(11.5, "01", "TRUST"), (22.9, "02", "YOURSELF"), (35.6, "03", "PEOPLE"), (46.8, "04", "PAIN"), (55.9, "05", "LISTEN")]

# gold cracks that draw across the frame: (source time, y)
CRACKS = [(7.12, 432), (17.30, 470)]

# headings: (start, end, kicker, [lines], [line_at], opts)  *word* = gold;  opts: size, boom, cinzel, fast
HEADS = [
    (0.0, 7.0, "", ["No advice works...", "until life *hits* you."], [-0.6, 3.4], {"size": 84}),
    (11.5, 15.6, "", ["We left it on *seen*."], [12.3], {"size": 86}),
    (16.5, 22.1, "", ["Then it *happens*.", "And the advice finally *lands*."], [16.9, 20.0], {"boom": True, "size": 80}),
    (22.9, 26.8, "JUST A MOVIE DIALOGUE?", ["“Take care of *yourself*.”"], [23.3], {"size": 82}),
    (26.8, 35.1, "", ["Until you need someone...", "and *no one* is there."], [28.2, 31.0], {"boom": True, "size": 80}),
    (35.6, 36.9, "", ["*RELATIONSHIP*"], [35.95], {"cinzel": True, "size": 84, "fast": True}),
    (36.9, 37.95, "", ["*FRIENDSHIP*"], [36.9], {"cinzel": True, "size": 84, "fast": True}),
    (37.95, 38.6, "", ["*MONEY*"], [37.95], {"cinzel": True, "size": 96, "fast": True}),
    (38.6, 39.7, "", ["*CAREER*"], [38.6], {"cinzel": True, "size": 96, "fast": True}),
    (39.9, 46.0, "", ["What people *leave* us."], [40.2], {"size": 84}),
    (46.8, 50.4, "BUT HONESTLY", ["Not every lesson comes", "from *good* days."], [47.2, 48.6], {"size": 76}),
    (51.5, 55.9, "", ["It *hurts*.", "You never *forget* it."], [53.6, 55.0], {"boom": True, "size": 84}),
    (55.9, 58.8, "SO NEXT TIME", ["When someone gives you *advice*,"], [56.2], {"size": 72}),
    (58.8, 62.8, "", ["Think *twice*.", "Don't *ignore* it."], [58.85, 61.1], {"boom": True, "size": 92}),
]

SUBS = [
    (0.0, 3.6, "In life, no matter how many times someone tells us,"),
    (3.6, 7.05, "we only understand it after we get knocked down."),
    (7.08, 10.15, "Welcome to the 2026 Rewind Series, Episode 8."),
    (11.5, 15.1, "When someone says “don't trust anyone”, we never take it seriously."),
    (16.5, 19.2, "But after something happens in our own life,"),
    (19.2, 22.1, "that's when we understand how big that advice really was."),
    (22.9, 25.3, "“You have to take care of yourself.”"),
    (25.3, 26.8, "To me, it sounded like a movie dialogue."),
    (26.8, 32.2, "But when we really need someone and there's no one around,"),
    (32.2, 35.1, "that's when we understand what it truly means."),
    (35.6, 39.7, "Same with relationships, friendship, money, career. Everything."),
    (39.9, 42.2, "Some people give us happiness,"),
    (42.2, 43.6, "some give us memories,"),
    (43.6, 46.0, "and some leave us with a good life lesson."),
    (46.8, 50.4, "But honestly, not everything we learn comes from good experiences."),
    (51.5, 53.6, "Some lessons come from bad ones too."),
    (53.6, 55.9, "They hurt a lot, and you can never forget them."),
    (55.9, 58.8, "So next time someone around you gives you advice,"),
    (58.8, 62.6, "think twice. Please don't brush it off."),
]

# B-roll: (start, end, clip, clip_in, focus_y, opts)
#   opts: full = fills the whole frame (portrait or 4K sources only), fx = focus x, flash = [local times of a warm flash],
#         punch = snap zoom 112% -> 100% on the cut, ramp = [(local_t, clip_t), ...] speed ramp keypoints
BROLL = [
    (0.0, 3.3, "rewind8_shatter2", 0.0, 0.5, {}),                       # slow-motion bottle burst on black
    (16.5, 19.2, "rewind8_shatter", 0.15, 0.5,                          # jar drops: 1.5x in, 0.5x as it bursts, then 1x
     {"ramp": [(0.0, 0.15), (0.8, 1.35), (1.9, 1.9), (2.7, 2.7)], "flash": [0.8]}),
    (19.2, 22.1, "rewind8_pickup", 3.9, 0.5, {}),                       # hands picking up the broken plate
    (28.1, 30.84, "rewind8_roadside", 1.0, 0.3, {}),                    # man alone by the road, phone in hand
    (30.84, 33.5, "rewind8_window", 2.0, 0.5, {"full": True}),          # "when we don't have anyone": silhouette alone
    (33.5, 35.1, "rewind8_rainstreet", 1.8, 0.5, {"full": True, "fx": 0.45}),  # rain on an Indian street at night
    (35.6, 36.9, "rewind8_walkaway", 1.0, 0.6, {"flash": [0.0], "punch": True}),   # RELATIONSHIP: she walks away
    (36.9, 37.95, "rewind8_highfive", 1.9, 0.6, {"flash": [0.0], "punch": True}),  # FRIENDSHIP: high five at sunset
    (37.95, 38.6, "rewind8_rupees", 2.0, 0.6, {"flash": [0.0], "punch": True}),    # MONEY: counting 500s
    (38.6, 39.7, "rewind8_typing", 2.0, 0.6, {"flash": [0.0], "punch": True}),     # CAREER: typing in the dark
    (51.5, 53.6, "rewind8_shard", 7.0, 0.52, {}),                       # "bad things": a broken mirror shard in a hand
    (53.6, 55.9, "rewind8_kintsugi_photo", 0.0, 0.3, {"full": True, "fx": 0.6, "flash": [0.0]}),  # "it hurts": the gold seam
    (55.9, 58.8, "rewind8_reach", 1.1, 0.55, {}),                        # "if someone tells you something": a hand reaching out
]
# designed panels: (start, end, name)
CARDS = [(11.5, 15.6, "chat"), (39.9, 46.0, "gifts")]
# sounds at source times: (time, kind)
SFX = [(11.85, "notify"), (17.30, "glass"), (7.15, "glint"), (53.62, "glint"),
       (31.05, "heart"), (31.75, "heart"), (35.95, "hit"), (36.9, "hit"), (37.95, "hit"), (38.6, "hit")]
