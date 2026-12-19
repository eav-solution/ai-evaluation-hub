"""Build index.html: text-on-screen promo cut to a HeyGen music bed.

Music (assets/music.m4a) is HeyGen bgm_002 from 13.33 s, so its drop lands at 8.0 s here.
It runs at 90 BPM: one beat is 2/3 s, and every scene starts on a beat.

Run: python3 build.py   (then: npx hyperframes check && npx hyperframes render)

assets/ is not committed (the repo is public; the audio is licensed for use inside the video):
  assets/demo.mp4  cp ../assets/demo.mp4 assets/
  assets/music.m4a HeyGen sound library track 8997d648065f4263b7861eac93ae64a1
                   (npx hyperframes media-use resolve --type bgm, signed in), then
                   ffmpeg -ss 13.333 -t 48 -i bgm_002.wav -c:a aac -b:a 192k assets/music.m4a
  assets/sfx/      typing error glitch-1 riser impact-bass-1 whoosh-short click-soft pop
                   sparkle (.mp3) from the HyperFrames bundled SFX (Pixabay licence)
"""
BEAT = 2 / 3


def b(n):
    return round(n * BEAT, 2)


# (id, first beat, last beat, demo.mp4 offset or None)
SCENES = [
    ("hook", 0, 8, None),       # the pain: a confident wrong answer
    ("vibes", 8, 12, None),     # the line
    ("brand", 12, 18, None),    # music drop at 8.0 s
    ("data", 18, 27, 12.6),
    ("metrics", 27, 36, 37.2),
    ("run", 36, 44, 52.6),
    ("report", 44, 54, 75.0),
    ("triplet", 54, 60, None),
    ("close", 60, 70, None),
]
T = {sid: dict(start=b(s), end=b(e), dur=round(b(e) - b(s), 2), offset=o) for sid, s, e, o in SCENES}
TOTAL = T["close"]["end"]

# Footage window: 1120x720 viewport onto the 1400x1070 recording, its own browser chrome (88 px) cropped.
VW, VH, RW, RH, CHROME = 1120, 720, 1400, 1070, 88
K = VW / RW


def camxy(z, cx, cy):
    """x/y/scale that put recording point (cx, cy) mid-viewport at zoom z, never past an edge."""
    s = K * z
    x = min(0, max(VW - RW * s, VW / 2 - cx * s))
    y = min(-CHROME * s, max(VH - RH * s, VH / 2 - cy * s))
    return x, y, s


def cam(z, cx, cy):
    x, y, s = camxy(z, cx, cy)
    return f"{{x: {x:.1f}, y: {y:.1f}, scale: {s:.4f}}}"


def words(text, cls="w"):
    return " ".join(f'<span class="{cls}">{w}</span>' for w in text.split())


def window(sid):
    s = T[sid]
    return f"""
        <div class="win">
          <div class="dots"><i></i><i></i><i></i></div>
          <div class="vp">
            {RING.get(sid, "")}<video id="shot-{sid}" src="assets/demo.mp4" muted playsinline class="clip shot"
              data-start="{s['start']}" data-duration="{s['dur']}" data-media-start="{s['offset']}"></video>
          </div>
        </div>"""


# A ring drawn on the footage around one UI detail, at the scene's last camera framing.
RING = {"report": '<div class="ring"></div>'}


def feature(sid, kicker, headline, chips):
    chip_html = "".join(f'<b class="c">{c}</b>' for c in chips)
    return f"""
        <div class="split">
          <div class="copy">
            <p class="kicker">{kicker}</p>
            <h2>{words(headline)}</h2>
            <div class="chips">{chip_html}</div>
          </div>{window(sid)}
        </div>"""


BODY = {
    "hook": f"""
        <div class="center hook">
          <h2 class="hl"><span class="h-a">Your AI sounds confident.</span><span class="h-b bad">It's also wrong.</span></h2>
          <div class="chat">
            <div class="msg user">What's your refund window?</div>
            <div class="msg bot">{words("You have 90 days for a full refund — no questions asked.", "t")}</div>
            <div class="verdict"><span class="x">✕</span> Policy says 30 days <span class="pill">Faithfulness 0.12</span></div>
          </div>
        </div>""",
    "vibes": """
        <div class="center">
          <h1 class="mega"><span class="v1">Vibes</span> <span class="v2">aren't</span> <span class="v3">a test suite.</span></h1>
        </div>""",
    "brand": """
        <div class="center">
          <div class="logo">E</div>
          <h1 class="name">AI Evaluation Hub</h1>
          <p class="lead">Measure every answer — <span class="accent">before your users do.</span></p>
        </div>""",
    "data": feature("data", "Datasets", "Turn your docs into a test set.",
                    ["CSV · JSON · JSONL", "Generate from PDF, DOCX, Markdown"]),
    "metrics": feature("metrics", "Metrics", "50 metrics. Each one explained.",
                       ["RAG", "Agentic", "Safety", "Structured output", "9 need no LLM judge"]),
    "run": feature("run", "Runs", "Test your live endpoint.",
                   ["Or answers already in your data", "Pick your judge model"]),
    "report": feature("report", "Reports", "See exactly where it fails.",
                      ["Row-level evidence", "Score distributions", "Export HTML · CSV · JSON"]),
    "triplet": """
        <div class="center">
          <h1 class="mega stack"><span class="p1">Repeatable.</span><span class="p2">Explainable.</span><span class="p3 accent">Exportable.</span></h1>
        </div>""",
    "close": """
        <div class="center">
          <div class="logo">E</div>
          <h1 class="name">AI Evaluation Hub</h1>
          <p class="lead">Stop guessing. <span class="accent">Start measuring.</span></p>
          <div class="cta">
            <span class="badge">Open source · Apache 2.0</span>
            <code class="cmd">$ docker compose up</code>
          </div>
          <p class="url">github.com/eav-solution/ai-evaluation-hub</p>
        </div>""",
}

# ---- motion: every move sits on the beat grid --------------------------------------------
A = []


def at(sid, beat):
    return round(T[sid]["start"] + beat * BEAT, 2)


def fromto(sel, frm, to, t, dur=0.55, ease="power3.out", extra=""):
    A.append(f'tl.fromTo("{sel}", {frm}, {{...{to}, duration: {dur}, ease: "{ease}"{extra}}}, {t});')


UP = "{opacity: 0, y: 40}"
IN = "{opacity: 1, y: 0}"

for sid, s in T.items():
    # scene in/out: short overlap so there is never an empty frame
    if s["start"] == 0:
        A.append(f'tl.set("#{sid}", {{opacity: 1}}, 0);')
    else:
        fromto(f"#{sid}", "{opacity: 0, scale: 1.03}", "{opacity: 1, scale: 1}", round(s["start"] - 0.12, 2), 0.35)
    A.append(f'tl.to("#{sid}", {{opacity: 0, scale: 0.98, duration: 0.25, ease: "power2.in"}}, {round(s["end"] - 0.25, 2)});')

# hook: question is up at 0 s (thumbnail), answer types in, verdict lands on beat 4, headline flips on beat 5
A.append('tl.set("#hook .h-b", {opacity: 0, y: 40}, 0);')
fromto("#hook .bot", "{opacity: 0, y: 20}", "{opacity: 1, y: 0}", 0.5, 0.3)
A.append('tl.fromTo("#hook .t", {opacity: 0}, {opacity: 1, duration: 0.05, stagger: 0.1}, 0.6);')
fromto("#hook .verdict", "{opacity: 0, scale: 1.4}", "{opacity: 1, scale: 1}", at("hook", 4), 0.3, "back.out(2)")
A.append(f'tl.to("#hook .bot", {{x: -10, duration: 0.05, repeat: 5, yoyo: true}}, {at("hook", 4)});')
# old line clears before the new one lands: the two share one slot
A.append(f'tl.to("#hook .h-a", {{opacity: 0, y: -50, duration: 0.15, ease: "power2.in"}}, {round(at("hook", 5) - 0.15, 2)});')
fromto("#hook .h-b", "{opacity: 0, y: 50}", IN, at("hook", 5), 0.3)

# vibes: one word per beat
for i, c in enumerate(["v1", "v2", "v3"]):
    fromto(f"#vibes .{c}", "{opacity: 0, y: 60, scale: 0.9}", "{opacity: 1, y: 0, scale: 1}", at("vibes", i), 0.35, "back.out(1.6)")

# brand: logo slams on the drop
fromto("#brand .logo", "{opacity: 0, scale: 2.2}", "{opacity: 1, scale: 1}", T["brand"]["start"], 0.45, "expo.out")
fromto("#brand .name", UP, IN, at("brand", 1))
fromto("#brand .lead", UP, IN, at("brand", 2))
A.append(f'tl.fromTo("#brand .center", {{scale: 1}}, {{scale: 1.04, duration: {T["brand"]["dur"]}, ease: "none"}}, {T["brand"]["start"]});')

# feature scenes: kicker, headline word by word, chips one per beat, camera moves on the footage
CAMERA = {
    # (beat, zoom, cx, cy) in recording pixels; first entry is the starting framing
    "data": [(0, 1.15, 700, 520), (3, 1.3, 800, 430), (6, 1.2, 700, 600)],
    "metrics": [(0, 1.2, 460, 760), (4, 1.6, 700, 590)],
    "run": [(0, 1.15, 700, 600), (2, 2.1, 440, 770), (5, 1.45, 960, 900)],
    "report": [(0, 1.0, 700, 540), (3.5, 1.8, 650, 820)],
}
for sid in ["data", "metrics", "run", "report"]:
    fromto(f"#{sid} .kicker", UP, IN, at(sid, 0), 0.45)
    A.append(f'tl.fromTo("#{sid} h2 .w", {UP}, {{...{IN}, duration: 0.45, ease: "power3.out", stagger: 0.08}}, {at(sid, 0.5)});')
    A.append(f'tl.fromTo("#{sid} .c", {{opacity: 0, x: -24}}, {{opacity: 1, x: 0, duration: 0.3, ease: "power3.out", stagger: {round(BEAT / 2, 3)}}}, {at(sid, 2.5)});')
    fromto(f"#{sid} .win", "{opacity: 0, x: 120}", "{opacity: 1, x: 0}", at(sid, 0), 0.7, "expo.out")
    moves = CAMERA[sid]
    A.append(f'tl.set("#shot-{sid}", {cam(*moves[0][1:])}, {T[sid]["start"]});')
    for beat, z, cx, cy in moves[1:]:
        A.append(f'tl.to("#shot-{sid}", {{...{cam(z, cx, cy)}, duration: 1.6, ease: "power2.inOut"}}, {at(sid, beat)});')

x, y, sc = camxy(*CAMERA["report"][-1][1:])
RING_BOX = (x + 822 * sc, y + 800 * sc, 66 * sc, 36 * sc)
A.append(f'tl.set("#report .ring", {{x: {RING_BOX[0]:.1f}, y: {RING_BOX[1]:.1f}, width: {RING_BOX[2]:.1f}, height: {RING_BOX[3]:.1f}}}, 0);')
fromto("#report .ring", "{opacity: 0, scale: 2.2}", "{opacity: 1, scale: 1}", at("report", 6), 0.4, "back.out(2)")

# metrics: count 0 -> 50 on the headline's number
A.append(
    f'const n = {{v: 0}}; tl.fromTo(n, {{v: 0}}, {{v: 50, duration: 1.2, ease: "power2.out", '
    f'onUpdate: () => {{ document.querySelector("#metrics h2 .w").textContent = Math.round(n.v); }}}}, {at("metrics", 0.5)});'
)

# triplet: one word per two beats
for i, c in enumerate(["p1", "p2", "p3"]):
    fromto(f"#triplet .{c}", "{opacity: 0, y: 50}", "{opacity: 1, y: 0}", at("triplet", 2 * i), 0.35, "back.out(1.6)")

# close
fromto("#close .logo", "{opacity: 0, scale: 0.6}", "{opacity: 1, scale: 1}", at("close", 0), 0.5, "back.out(1.8)")
for i, c in enumerate(["name", "lead", "cta", "url"]):
    fromto(f"#close .{c}", UP, IN, at("close", 1 + i), 0.5)
A.append(f'tl.fromTo("#close .center", {{scale: 1}}, {{scale: 1.03, duration: {T["close"]["dur"]}, ease: "none"}}, {T["close"]["start"]});')

# ---- sound: HeyGen music bed + bundled SFX on the visible hits --------------------------
SFX = [
    # (file, start, length, volume, media start)
    ("typing", 0.6, 1.4, 0.35, 0),
    ("error", round(at("hook", 4) - 0.45, 2), 0.7, 0.5, 0.45),  # its sound sits at 0.5-1.0 s of the file
    ("glitch-1", round(at("hook", 5) - 0.05, 2), 0.6, 0.35, 0),
    ("riser", 4.8, 3.2, 0.3, 1.2),  # file peaks at 3-4.3 s: peak lands on the drop
    ("impact-bass-1", T["brand"]["start"], 2.1, 0.55, 0),
    *[("whoosh-short", round(T[s]["start"] - 0.15, 2), 0.57, 0.35, 0) for s in ["data", "metrics", "run", "report"]],
    *[("click-soft", at("triplet", 2 * i), 0.36, 0.5, 0) for i in range(3)],
    ("pop", at("report", 6), 0.72, 0.5, 0),
    ("sparkle", at("close", 3), 1.8, 0.35, 0),
]
audio = [
    f'<audio id="music" src="assets/music.m4a" data-start="0" data-duration="{TOTAL}" '
    f'data-volume="0.85" data-fade-in="0.3" data-fade-out="2.5" data-track-index="2"></audio>'
]
for i, (f, st, ln, vol, ms) in enumerate(SFX):
    audio.append(
        f'<audio id="sfx-{i}" src="assets/sfx/{f}.mp3" data-start="{st}" data-duration="{ln}" '
        f'data-media-start="{ms}" data-volume="{vol}" data-track-index="{3 + i % 2}"></audio>'
    )

NL = "\n"
scenes = NL.join(f'    <section id="{sid}" class="scene">{BODY[sid]}\n    </section>' for sid in T)
html = f"""<!doctype html>
<!-- Generated by build.py — edit there, then run: python3 build.py -->
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1920, height=1080" />
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@500&display=swap" />
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
  <style>
    :root {{ --ground: #07081a; --ink: #f5f6ff; --muted: #a3a8cc; --accent: #8b8ff9; --bad: #ff5c6c; --good: #3ddc84; }}
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    html, body {{ width: 1920px; height: 1080px; overflow: hidden; background: var(--ground); }}
    #root {{ position: relative; width: 100%; height: 100%; font-family: Inter, sans-serif; color: var(--ink);
      background: radial-gradient(1100px 700px at 80% 20%, #262a7a 0%, transparent 70%),
                  radial-gradient(900px 640px at 8% 95%, #171a48 0%, transparent 70%), var(--ground); }}
    .scene {{ position: absolute; inset: 0; opacity: 0; }}
    .center {{ height: 100%; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 30px; text-align: center; }}
    h1 {{ font-weight: 900; letter-spacing: -0.04em; line-height: 1.02; }}
    h2 {{ font-size: 80px; font-weight: 800; letter-spacing: -0.035em; line-height: 1.04; }}
    .w {{ display: inline-block; }}
    .accent {{ color: var(--accent); }}
    .bad {{ color: var(--bad); }}
    .mega {{ font-size: 150px; }}
    .mega span {{ display: inline-block; }}
    .stack {{ display: flex; flex-direction: column; gap: 6px; }}
    .name {{ font-size: 112px; }}
    .lead {{ font-size: 50px; font-weight: 500; color: var(--muted); }}
    .logo {{ width: 160px; height: 160px; border-radius: 40px; display: grid; place-items: center; font-size: 100px; font-weight: 900;
      background: linear-gradient(135deg, #9a9dfb, #4f46e5); box-shadow: 0 30px 100px rgba(99, 102, 241, .6); }}
    /* hook */
    .hook {{ gap: 56px; }}
    .hl {{ position: relative; height: 100px; width: 1500px; font-size: 92px; }}
    .hl span {{ position: absolute; left: 0; right: 0; }}
    .chat {{ width: 1100px; display: flex; flex-direction: column; gap: 22px; text-align: left; }}
    .msg {{ font-size: 40px; font-weight: 500; padding: 26px 34px; border-radius: 28px; max-width: 900px; line-height: 1.3; }}
    .user {{ align-self: flex-end; background: #4f46e5; border-bottom-right-radius: 8px; }}
    .bot {{ align-self: flex-start; background: #1b1e3f; border: 1px solid #2f3363; border-bottom-left-radius: 8px; }}
    .verdict {{ align-self: flex-start; display: flex; align-items: center; gap: 18px; font-size: 36px; font-weight: 700; color: var(--bad);
      padding: 16px 26px; border-radius: 18px; background: rgba(255, 92, 108, .12); border: 2px solid rgba(255, 92, 108, .7); }}
    .x {{ font-size: 40px; }}
    .pill {{ font-size: 30px; padding: 6px 16px; border-radius: 999px; background: var(--bad); color: #1a0508; }}
    /* features */
    .split {{ height: 100%; display: flex; align-items: center; gap: 64px; padding: 0 96px; }}
    .copy {{ width: 580px; flex: none; display: flex; flex-direction: column; gap: 30px; }}
    .kicker {{ font-size: 30px; font-weight: 800; letter-spacing: .16em; text-transform: uppercase; color: var(--accent); }}
    .chips {{ display: flex; flex-wrap: wrap; gap: 14px; }}
    .chips b {{ font-size: 30px; font-weight: 600; padding: 12px 24px; border-radius: 999px; background: rgba(139, 143, 249, .16); border: 1px solid rgba(139, 143, 249, .5); }}
    .win {{ width: {VW}px; flex: none; border-radius: 20px; overflow: hidden; background: #fff;
      box-shadow: 0 50px 140px rgba(0, 0, 0, .6), 0 0 0 1px rgba(255, 255, 255, .1); }}
    .dots {{ height: 36px; background: #eceef5; display: flex; align-items: center; gap: 9px; padding: 0 18px; }}
    .dots i {{ width: 13px; height: 13px; border-radius: 50%; background: #c9ccd9; }}
    .vp {{ position: relative; width: {VW}px; height: {VH}px; overflow: hidden; background: #fff; }}
    .ring {{ position: absolute; left: 0; top: 0; z-index: 2; opacity: 0; border: 5px solid var(--bad); border-radius: 14px;
      box-shadow: 0 0 0 9999px rgba(7, 8, 26, .35), 0 0 30px rgba(255, 92, 108, .8); }}
    .shot {{ position: absolute; left: 0; top: 0; width: {RW}px; height: {RH}px; transform-origin: 0 0; }}
    /* close */
    .cta {{ display: flex; gap: 22px; align-items: center; margin-top: 10px; }}
    .badge {{ font-size: 32px; font-weight: 700; padding: 14px 28px; border-radius: 999px; color: #c9f7dc; background: rgba(61, 220, 132, .14); border: 1px solid rgba(61, 220, 132, .55); }}
    .cmd {{ font-family: "JetBrains Mono", monospace; font-size: 34px; padding: 14px 28px; border-radius: 14px; background: #0f1130; border: 1px solid #2f3363; }}
    .url {{ font-size: 34px; color: var(--muted); }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1920" data-height="1080">
{scenes}
{NL.join("    " + a for a in audio)}
  </div>
  <script>
  const tl = gsap.timeline({{ paused: true }});
{NL.join("  " + a for a in A)}
  window.__timelines = window.__timelines || {{}};
  window.__timelines["main"] = tl;
  tl.seek(0);
  </script>
</body>
</html>
"""
open("index.html", "w").write(html)
print(f"index.html: {len(T)} scenes, {TOTAL}s")
