"""Story Reels from the Rajini podcast: one Reel per story (user's pick, 2026-12-11), no bloopers.

Each story lists subtitle entries of the exported episode .srt (1-based entry numbers) as runs; a run plays as one
continuous stretch of the take. 'hook' is a short strong line played first (entries, or explicit take times).
"""
STORIES = [
    {"id": "kid", "title": "THE ARUNACHALAM KID", "music": "Touching Moments Two - Higher", "end": "swell",
     "hook": [204, 205], "runs": [[200, 201], [204, 208], [213, 214], [219, 223]], "key": "ARUNACHALAM"},
    {"id": "tidel", "title": "THE TIDEL PARK RUN", "music": "Run Amok", "end": "bigslam",
     "hook": ("t2", 490.45, 492.62, "We literally ran all the way from Tidel Park!"), "runs": [[234, 234], [236, 236], [239, 245]], "key": "KAMAL"},
    {"id": "pindrop", "title": "PIN-DROP SILENCE", "music": "Investigations", "end": "bigslam",
     "hook": [265], "runs": [[249, 249], [253, 253], [255, 255], [259, 259], [262, 265], [271, 272], [274, 274]], "key": "RAJINIKANTH"},
    {"id": "tickets", "title": "10 TICKETS", "music": "Sneaky Snitch", "end": "bigslam",
     "hook": [93], "runs": [[88, 101]], "key": "TICKETS"},
    {"id": "footwear", "title": "SUPERSTAR? JUST RAJINI", "music": "massbed", "end": "bigslam",
     "hook": [449], "runs": [[444, 449], [451, 451]], "key": "RAJINI"},
    {"id": "kamal", "title": "RAJINI VS KAMAL", "music": "massbed", "end": "bigslam",
     "hook": [363], "runs": [[362, 365], [371, 372], [395, 396], [388, 389]], "key": "KAMAL"},
    {"id": "raana", "title": "RAANA DREAMS", "music": "Dreamer", "end": "swell",
     "hook": None, "runs": [[410, 410], [416, 422], [423, 423]], "key": "DREAMS"},
    {"id": "annamalai", "title": "THE ANNAMALAI MOMENT", "music": "Heartwarming", "end": "swell",
     "hook": None, "runs": [[154, 160], [170, 175], [179, 179]], "key": "THALAIVAR"},
    {"id": "fan", "title": "A WISH FROM A FAN", "music": "Inspired", "end": "swell",
     "hook": [518, 519], "runs": [[502, 508], [522, 524]], "key": "FAN"},
]

# where two subtitle fragments join without the punctuation that was spoken
TEXT_FIX = {
    "meet Thalaivar I want": "meet Thalaivar, I want", "photographer not shouting": "photographer, not shouting",
    "reach you but doing": "reach you, but doing", "\"Thalaiva naan": "\"Thalaiva, naan",
    "bookings will Yeah,": "bookings will open. Yeah,", "overboard there might": "overboard. There might",
    "fight over him I used": "fight over him, I used", "he wears even if": "he wears. Even if",
    "vs. Rajini I'll always": "vs. Rajini. I'll always", "goes to a spot stands there": "goes to a spot, stands there",
    "duties I too": "duties, I too", "a bit I only do": "a bit, I only do", "music what happens": "music, what happens",
    "creative field did I": "creative field, did I", "I admire it makes": "I admire, it makes",
    "saw the name I remember": "saw the name. I remember", "running like that we missed": "running like that, we missed",
    "First Day First Show regardless": "First Day First Show, regardless", "guy whatever,": "guy, whatever,",
    "Kochadaiiyaan came out and": "Kochadaiiyaan came out, and", "fan moment and \"Dreams\"": "fan moment. And \"Dreams\"",
    "Thyagaraja theatre.": "Thyagaraja theatre.", "Kamal fan and I took": "Kamal fan, and I took",
}
