"""Version 2 ("10/10") content cuts for the Rajini birthday podcast: repeated points, re-asked questions and asides.
Every story stays. Each cut is (take, start s, end s, why); make_ep drops these stretches (edges snap to pauses).

  python stories/bday-v1/cuts_v2.py      writes stories/bday-v1/plan2.html (the review page, v1 times + cut text)
"""
CUTS = [
    ("t1", 90.1, 103.5, "Repeats the welcome: first podcast, happy to have my brother on"),
    ("t1", 176.1, 191.0, "Host explains again why we are doing this podcast (already in the welcome)"),
    ("t1", 191.0, 193.2, "\"So, let's get into it\" right after the chapter card"),
    ("t1", 272.1, 285.1, "\"The Rajini wave\" and \"I don't know why\" said a second time"),
    ("t1", 300.1, 309.9, "Host's list of other favourite heroes; the chapter ends on the goosebumps line"),
    ("t1", 465.0, 472.1, "\"I follow that strictly\" said twice"),
    ("t1", 598.0, 605.4, "\"My friends and clients know\" said twice"),
    ("t2", 29.7, 48.0, "Host's view on cinema cut to one line before his Annamalai story"),
    ("t2", 109.5, 123.0, "Restates \"one movie can't change your life\""),
    ("t2", 203.1, 221.8, "Ticket sharing again (already told in First Day First Show)"),
    ("t2", 388.0, 400.9, "\"That's from Baba, right?\" \"Yes.\" \"Right, okay.\" and \"I post it every time\" again"),
    ("t2", 510.0, 521.6, "Retells the Rajini fan and Kamal fan run he has just told"),
    ("t2", 683.5, 705.6, "Pin-drop silence told again, with a Thala / Thalapathy comparison"),
    ("t2", 715.0, 729.1, "Host recaps the story; the chapter now ends on Arun's \"unforgettable moment\""),
    ("t2", 802.3, 824.5, "Host's long view on intro songs before his next question"),
    ("t2", 962.2, 974.0, "\"Nobody else could do it\" said three ways before the strongest one"),
    ("t2", 1015.8, 1025.5, "\"Thalaivar as a villain is very special\" said again"),
    ("t2", 1070.1, 1082.3, "Host's \"you know what's coming... controversy\" build-up"),
    ("t2", 1147.8, 1157.1, "\"We can't let either of them down\" said again"),
    ("t2", 1241.0, 1249.0, "Host aside before his compliment"),
    ("t2", 1292.2, 1322.4, "The photography-and-Kamal point made a second time"),
    ("t2", 1346.8, 1360.6, "Host's aside on how businesses get named"),
    ("t2", 1522.8, 1542.8, "Second round of \"young people judge without checking\""),
    ("t2", 1605.8, 1615.8, "\"People believe negativity\" said again"),
    ("t2", 1696.8, 1708.8, "\"The power is in the name\" said again"),
    ("t2", 1830.8, 1857.2, "List of comfort films, so rapid fire stays rapid"),
    ("t2", 1979.5, 2012.7, "Enthiran villain story told again (already in Rajini the Villain)"),
    ("t2", 2202.8, 2216.2, "\"We'll meet in another podcast\" (said again in the 1:30 AM outro)"),
    ("t2", 2302.8, 2326.8, "\"Not scripted, just a casual chat\" outro trimmed"),
]


def page():
    import html
    import json
    import sys
    sys.argv = ["x", "stories/bday-v1/work/bday_ep.json"]
    src = open("engine/longform.py", encoding="utf-8").read().split("\nif __name__")[0]
    ns = {"__name__": "lf"}
    exec(compile(src, "lf", "exec"), ns)
    E, CL, ST = ns["E"], ns["CLIPS"], ns["STARTS"]
    titles = [t for t, _ in json.load(open("stories/bday-v1/work/chapters.json", encoding="utf-8"))]
    chs = [(ST[ns["BY_ID"][f"ch{i + 1}"]] / 30, titles[i]) for i in range(len(titles))]

    def v1(src_, t):  # output seconds in version 1 for a source time (nearest kept clip)
        best = None
        for c, s0 in zip(CL, ST):
            if c.get("src") == src_ and "in" in c and not c["id"].startswith(("hook", "bl")):
                d = 0 if c["in"] <= t <= c["out"] else min(abs(t - c["in"]), abs(t - c["out"]))
                o = s0 / 30 + min(max(t, c["in"]), c["out"]) - c["in"]
                if best is None or d < best[0]:
                    best = (d, o)
        return best[1]

    def mmss(t):
        return f"{int(t // 60)}:{int(t % 60):02d}"

    rows, by_ch, total = [], {}, 0.0
    for src_, a, b, why in CUTS:
        said = " ".join(ln["text"] for ln in E["subs"] if ln["src"] == src_ and a - 0.3 <= (ln["s"] + ln["e"]) / 2 <= b + 0.3)
        o = v1(src_, a)
        ch = max(k for k, (s, _) in enumerate(chs) if s <= o + 1) if o >= chs[0][0] - 1 else -1
        name = titles[ch].title() if ch >= 0 else "Welcome"
        if o >= ST[ns["BY_ID"]["late"]] / 30:
            name = "1:30 AM Outro"
        by_ch[name] = by_ch.get(name, 0) + (b - a)
        total += b - a
        rows.append(f"<tr><td>{mmss(o)}</td><td>{html.escape(name)}</td><td>{b - a:.0f} s</td><td><q>{html.escape(said) or '(no subtitle)'}</q></td><td>{html.escape(why)}</td></tr>")
    v1_len = ST[-1] / 30
    v2_len = v1_len - total - 60 - 9 - 5  # pauses ~1 min, shorter poster intro ~9 s, shorter hook ~5 s
    bars = []
    for k, (s, t) in enumerate(chs):
        e = chs[k + 1][0] if k + 1 < len(chs) else ST[ns["BY_ID"]["late"]] / 30
        cut = by_ch.get(t.title(), 0)
        bars.append(f"<div class=bar><span>{k + 1}. {html.escape(t.title())}</span><div class=track><i style='width:{(e - s) / 360 * 100:.1f}%'></i>"
                    f"<b style='width:{cut / 360 * 100:.1f}%'></b></div><em>{mmss(e - s)} &rarr; {mmss(e - s - cut)}</em></div>")
    tpl = open("stories/bday-v1/plan2_tpl.html", encoding="utf-8").read()
    out = (tpl.replace("{{ROWS}}", "\n".join(rows)).replace("{{BARS}}", "\n".join(bars)).replace("{{N}}", str(len(CUTS)))
           .replace("{{CUTMIN}}", f"{total / 60:.1f}").replace("{{V1}}", mmss(v1_len)).replace("{{V2}}", mmss(v2_len)))
    open("stories/bday-v1/plan2.html", "w", encoding="utf-8").write(out)
    print("plan2.html:", len(CUTS), "cuts,", round(total / 60, 1), "min; v1", mmss(v1_len), "-> about", mmss(v2_len))


if __name__ == "__main__":
    page()
