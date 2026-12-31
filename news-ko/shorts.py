"""Vertical Shorts (1080x1920) from the daily news. One Short is one story, about 25 to 40 seconds.
Usage: python shorts.py daily_content.json shorts.json outdir   -> outdir/<id>/video.mp4 and check_sceneN.jpg   (see README.md, "Shorts")
Voice, listening check and film assembly are the daily builder's own functions; make_video.py is not changed by this file."""
import json, os, re, sys
DAILY, SPEC, OUT = sys.argv[1:4]; ONLY = sys.argv[4] if len(sys.argv) > 4 else None
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
S = json.load(open(SPEC, encoding="utf-8"))
if ONLY is None and len(S["shorts"]) > 1:   # the daily builder keeps its folders in globals, so every Short gets its own process
    import subprocess
    for x in S["shorts"]: subprocess.run([sys.executable, os.path.abspath(__file__), DAILY, SPEC, OUT, x["id"]], check=True)
    sys.exit()
X = next(x for x in S["shorts"] if ONLY in (None, x["id"]))
sys.argv = [sys.argv[0], DAILY, os.path.join(OUT, X["id"])]
import make_video as mv
mv.W, mv.H = 1080, 1920
E, UPC, DNC = mv.E, mv.UPC, mv.DNC
# YouTube covers the bottom (about 400 px) and the lower right edge: nothing important below y=1500.
CSS = """
*{box-sizing:border-box;margin:0;padding:0;word-break:keep-all}
body{width:1080px;height:1920px;overflow:hidden;background:#0a1020;font-family:'Pretendard',sans-serif;color:#eef2f9;font-variant-numeric:tabular-nums;letter-spacing:-.02em}
.a{position:absolute;left:60px;right:60px}
.top{top:150px;display:flex;align-items:center;gap:18px;font-size:38px;font-weight:700}.top svg{width:60px;height:60px}.top i{font-style:normal;margin-left:auto;color:#c9d3e6}
.lab{top:246px;font-size:42px;font-weight:700;color:#ff8a63}
.hl{top:304px;font-size:104px;font-weight:900;line-height:1.16;letter-spacing:-.045em;color:#fff;white-space:nowrap}.hl em{font-style:normal;color:#ffe14d}
.pn{top:570px;height:650px;background:#111b30;border:2px solid #26344f;border-radius:20px;overflow:hidden;padding:40px 44px;display:flex;flex-direction:column;justify-content:center}
.cap{top:1250px;height:190px;font-size:54px;font-weight:700;line-height:1.32;display:flex;align-items:center}
.ft{top:1452px;font-size:31px;font-weight:500;color:#b7c4dc;display:flex;gap:18px;white-space:nowrap}.ft b{color:#ffe14d;font-weight:700}
.t{font-size:42px;font-weight:700;color:#b7c4dc;margin-bottom:26px}
.flow{display:flex;align-items:center;justify-content:space-between}.flow div{width:370px;height:330px;border-radius:18px;background:#1a2744;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;font-size:42px;font-weight:600;color:#c9d3e6}.flow div b{font-size:92px;font-weight:900;color:#fff}
.nm{padding:24px 0}.nm+.nm{border-top:2px solid #26344f}.nm b{display:block;font-size:124px;font-weight:900;line-height:1.12;letter-spacing:-.045em;white-space:nowrap}.nm span{font-size:44px;font-weight:600;color:#c9d3e6}
.br{display:grid;grid-template-columns:270px 1fr 220px;align-items:center;height:118px;font-size:46px;font-weight:700}.br u{position:relative;height:58px;display:block}.br u:before{content:'';position:absolute;left:50%;top:-30px;bottom:-30px;width:2px;background:#5c6b88}.br i{position:absolute;top:0;height:58px}.br b{text-align:right;font-size:54px;font-weight:800}
.li{font-size:50px;font-weight:700;line-height:1.3;padding:24px 0;border-top:2px solid #26344f;display:flex;gap:24px}.li b{color:#ff8a63}
.go{margin-top:20px;background:#ff6b3d;color:#fff;border-radius:16px;font-size:54px;font-weight:800;text-align:center;padding:24px}
@keyframes up{from{opacity:0;transform:translateY(36px)}to{opacity:1;transform:none}}@keyframes gx{from{transform:scaleX(0)}to{transform:scaleX(1)}}@keyframes wp{from{clip-path:inset(0 100% 0 0)}to{clip-path:inset(0 0 0 0)}}
.u{animation:up .45s ease-out both}.g{animation:gx .8s cubic-bezier(.2,.7,.2,1) .15s both}.w{animation:wp 1.5s cubic-bezier(.3,0,.2,1) .1s both}
"""
def panel(p, still):
    """still: the opening screen shows everything from its first frame, because that frame is what people see while swiping."""
    k = p["type"]; u = lambda i: "" if still else f' style="animation-delay:{.12 + i * .28:.2f}s"'; c = "" if still else " u"; t = f'<div class="t">{E(p["title"])}</div>' if p.get("title") else ""
    if k == "flow":
        a, b = p["from"], p["to"]; ar = '<svg class="g" style="transform-origin:0 50%" width="120" height="90" viewBox="0 0 120 90"><path d="M4 45H86M62 14L104 45L62 76" fill="none" stroke="#ff6b3d" stroke-width="14"/></svg>'
        return t + f'<div class="flow"><div><b>{E(a[0])}</b>{E(a[1])}</div>{ar}<div><b>{E(b[0])}</b>{E(b[1])}</div></div>'
    if k == "nums":
        col = lambda v: UPC if v.startswith("+") else DNC if v.startswith("-") else "#fff"
        return t + "".join(f'<div class="nm{c}"{u(i)}><b style="color:{col(v)}">{E(v)}</b><span>{E(l)}</span></div>' for i, (v, l) in enumerate(p["items"]))
    if k == "bars":
        m = max(abs(v) for _, v in p["items"])
        return t + "".join(f'<div class="br"><span>{E(n)}</span><u><i class="g" style="background:{mv.cc(v)};width:{abs(v)/m*48:.1f}%;{"left:50%;transform-origin:0 50%" if v >= 0 else "right:50%;transform-origin:100% 50%"}"></i></u><b style="color:{mv.cc(v)}">{v:+.1f}%</b></div>' for n, v in p["items"])
    if k == "chart":
        R = mv.MK["H"][-p.get("sessions", 22):]; V = [r[3] for r in R]; lo, hi = min(V), max(V); n = len(R); col = mv.cc(mv.MK["chg"])
        P = [(10 + 740 * i / (n - 1), 400 - (v - lo) / (hi - lo) * 330) for i, v in enumerate(V)]; ln = " ".join(f"{x:.0f},{y:.0f}" for x, y in P); ex, ey = P[-1]
        ax = "".join(f'<text x="{P[i][0]:.0f}" y="480" fill="#b7c4dc" font-size="36" text-anchor="{a}">{R[i][0].month}/{R[i][0].day}</text>' for i, a in ((0, "start"), (n // 2, "middle"), (n - 1, "middle")))
        g = "".join(f'<line x1="0" x2="870" y1="{y}" y2="{y}" stroke="#26344f" stroke-width="2"/>' for y in (70, 180, 290, 400))
        return t + f'<svg width="870" height="490" viewBox="0 0 870 490" font-family="Pretendard" font-weight="600">{g}{ax}<g class="w"><polygon points="{P[0][0]:.0f},430 {ln} {ex:.0f},430" fill="{col}" fill-opacity=".14"/><polyline points="{ln}" fill="none" stroke="{col}" stroke-width="9" stroke-linejoin="round"/></g><circle cx="{ex:.0f}" cy="{ey:.0f}" r="13" fill="#fff" stroke="{col}" stroke-width="7"/><text x="868" y="{ey-28:.0f}" fill="#fff" font-size="50" font-weight="800" text-anchor="end">${V[-1]:.0f}</text></svg>'
    if k == "end":
        return t + "".join(f'<div class="li{c}"{u(i)}><b>·</b><span>{E(x)}</span></div>' for i, x in enumerate(p["items"])) + f'<div class="go">{E(p.get("button", "오늘의 본편 영상"))}</div>'
    raise SystemExit(f"unknown panel {k}")
def html(s, i):
    hl = "<br>".join(re.sub(r"\*(.+?)\*", r"<em>\1</em>", E(x)) for x in X["headline"])
    return f"""<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="a top">{mv.LOGO}<span>{mv.NAME}</span><i>{E(mv.C["date_short"])}</i></div>
<div class="a lab">{E(X["label"])}</div><div class="a hl">{hl}</div><div class="a pn">{panel(s["panel"], i == 0)}</div><div class="a cap"><div>{E(s["caption"]).replace(chr(10), "<br>")}</div></div>
<div class="a ft"><b>투자 권유가 아닙니다</b><span>자료: {E(X["source"])}</span></div></body></html>"""
if __name__ == "__main__":
    assert len(X["headline"]) <= 2, "the headline has at most 2 lines"
    bad = [s["say"] for s in X["scenes"] if re.search(r"[0-9A-Za-z$%]", s["say"])]; assert not bad, f"narration must be Hangul only: {bad}"
    os.environ["ANT_VOICES"] = X.get("voice", "5:1.4")
    seg = [dict(html=html(s, i), nar=s["say"], box=(0, 0, 1080, 1920), first=False, last=False) for i, s in enumerate(X["scenes"])]
    a = mv.tts([x["nar"] for x in seg]); durs = [round((d + (.35 if i < len(a) - 1 else 1.0)) * 30) / 30 for i, d in enumerate(a)]
    mv.shots_and_film(seg, durs); mv.render(durs, seg)
    cut = mv.check_film(list(zip(durs, seg)))
    if cut: sys.exit("FILM CHECK FAILED, speech is cut off at:\n" + "\n".join(cut))
    assert sum(durs) < 60, "keep a Short under a minute"
    print("VOICE CHECK OK"); print("OK", X["id"], round(sum(durs), 1), "seconds")
