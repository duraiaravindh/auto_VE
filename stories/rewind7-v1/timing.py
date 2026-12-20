"""rewind7 timing, in SOURCE seconds of the raw take.
Word anchors from faster-whisper (English mode, 2026-12-19) + speech-energy pauses:
  cried all night 0.98-2.92 | next morning..nothing happened 3.2-5.4 | do you remember 5.4-6.4 | Welcome..Episode 7 6.84-9.6
  thoughts..loud 10.4-12.9 | can't tell anyone 13.3-14.3 | weight 15.0-18.5 | where life is going 18.5-20.1
  think about all this 20.7-23.0 | tears..sleep 23.0-25.6 | next morning (alarm) 26.6 | wash face..office 28.0-31.7
  friends 32.4 | casual 33.8-35.6 | normal 36.0-38.6 | but only we know..night 38.7-41.3 | happiest moments 42.0-45.5
  silently crossed 46.5-51.1 | to tell the truth..strong 51.5-53.6 | surviving..nights 55.0-57.5 | if you've..passed 58.4-61.8
  you are not alone 62.5-63.6
"""
START, END = 0.0, 63.84

# phases: (start, palette, blend seconds)
PHASES = [(0.0, "night", 0.0), (26.6, "day", 0.8), (38.7, "night", 1.4), (51.4, "dawn", 2.2)]
ALARM = 26.6
SERIES = (6.75, 9.85)
MUSIC_SWITCH = 51.0
ENDCARD_TEXT = ("You are *not alone*.", "2026 REWIND  ·  EPISODE 07")

# headings: (start, end, kicker, [lines], [line_at], opts)   *word* = accent colour; boom = soft low hit
HEADS = [
    # hook: fully drawn on frame 0 (line time before the start), second line on "next morning"
    (0.0, 6.6, "", ["Cried all night.", "Normal by *morning*."], [-0.6, 3.9], {"boom": True}),
    # 6.75-9.85 series stamp; 10.2-22.9 no heading: the notes carry the loud thoughts, the face breathes
    (22.95, 26.5, "", ["Crying *quietly*."], [23.1], {"size": 84}),
    (26.6, 31.8, "NEXT MORNING", ["Wash face.", "Get ready.", "*Office.*"], [28.3, 29.7, 31.0], {"size": 74}),
    # 31.8-38.65 no heading: plain face while he talks about acting normal
    (38.7, 41.9, "BUT", ["Only *we* know."], [39.0], {"boom": True, "size": 86}),
    (41.9, 46.4, "", ["Everyone sees *this*."], [42.4], {"size": 80}),
    (46.4, 51.2, "", ["Nobody sees *this*."], [46.6], {"size": 80}),
    (51.2, 54.9, "TO BE HONEST", ["You don't have to be", "*strong* every day."], [52.3, 53.4], {"size": 74}),
    (54.9, 58.3, "", ["Some nights,", "*surviving* is enough."], [55.1, 56.9], {"boom": True, "size": 80}),
    # 58.3-62.4 no heading: let the lead-in to the last line breathe
    (62.4, 64.2, "", ["You are *not alone*."], [62.5], {"boom": True, "size": 92}),
]

# English subtitles (user's transcript, translated lines kept)
SUBS = [
    (0.0, 3.1, "Do you remember crying all night without anyone knowing,"),
    (3.1, 6.6, "and acting like nothing happened the next morning?"),
    (6.75, 9.85, "Welcome to the 2026 Rewind Series, Episode 7."),
    (10.2, 13.3, "Only at night, some thoughts get really loud."),
    (13.3, 15.0, "Things we can't tell anyone,"),
    (15.0, 18.5, "the weight we've carried in our hearts for so long,"),
    (18.5, 20.6, "the confusion of not knowing where life is going..."),
    (20.6, 22.95, "When we think about all of this,"),
    (22.95, 24.4, "tears come without us even realising."),
    (24.4, 26.5, "We fall asleep crying."),
    (26.5, 28.0, "The next morning, the alarm rings, we wake up,"),
    (28.0, 31.8, "wash our face, get ready and go to the office."),
    (31.8, 33.8, "We laugh and talk with friends,"),
    (33.8, 36.0, "stay very casual at the office,"),
    (36.0, 38.65, "and act normal with everyone around us."),
    (38.65, 41.9, "But only we know what we feel at night."),
    (41.9, 46.4, "Everyone around us knows our happiest moments."),
    (46.4, 51.2, "But they have no idea about the nights we silently got through."),
    (51.2, 54.9, "To be honest, we don't have to be strong every day."),
    (54.9, 58.3, "Some nights, just surviving is enough."),
    (58.3, 62.4, "If you've gone through nights you couldn't talk about, or cried through..."),
    (62.4, 64.2, "you are not alone."),
]

# the loud thoughts as handwritten slips in the top band: (start, end, text, x_center, y_center)
NOTES = [
    (13.35, 20.6, "things I can't tell anyone", 430, 232),
    (15.6, 20.6, "the weight I carry", 690, 352),
    (18.55, 20.6, "where is my life going?", 470, 462),
]

# B-roll: (start, end, clip, clip_in, kind)   panel = framed above the face, full = whole screen
BROLL = [
    (0.0, 3.0, "cry001", 1.5, "panel"),          # a woman sobbing in the dark: "cried all night"
    (22.95, 24.4, "cry003", 20.0, "panel"),      # a man in tears at a video message: "tears come"
    (24.4, 26.5, "cry001", 19.0, "panel"),       # the woman, cried out, looking down: "we fall asleep crying"
    (26.6, 30.3, "cry02", 0.0, "full"),          # morning routine montage: alarm, brush, shoes, bag
]
# designed cards in the panel: (start, end, name)
CARDS = [(41.9, 46.4, "seen"), (46.4, 51.2, "survived")]
