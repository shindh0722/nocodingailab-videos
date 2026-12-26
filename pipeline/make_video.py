"""Anthropic Daily/Weekly News video builder.
Usage: python3 make_video.py content.json outdir
Writes outdir/video.mp4 and outdir/thumb.png. See example_content.json for the input format."""
import subprocess, os, sys, json, html as _html
from playwright.sync_api import sync_playwright

W, H, FPS = 1920, 1080, 30
C = json.load(open(sys.argv[1], encoding="utf-8"))
OUTDIR = os.path.abspath(sys.argv[2]); os.makedirs(OUTDIR, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(OUTDIR, "work"); os.makedirs(WORK, exist_ok=True)
def E(s): return _html.escape(str(s), quote=False)

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1920px;height:1080px;background:transparent;font-family:'Fira Sans',sans-serif;color:#f2f4fb;overflow:hidden}
.bg{position:absolute;inset:0;background:radial-gradient(1100px 800px at 80% 30%,#23357a 0%,rgba(35,53,122,0) 62%),radial-gradient(900px 700px at 0% 100%,#5a2330 0%,rgba(90,35,48,0) 60%),linear-gradient(135deg,#070a16 0%,#0c1330 55%,#070a16 100%)}
.grid{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.04) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.04) 1px,transparent 1px);background-size:64px 64px;mask-image:radial-gradient(circle at 76% 50%,#000 0%,transparent 68%)}
.slash{position:absolute;right:-120px;top:-200px;width:520px;height:1500px;background:linear-gradient(180deg,rgba(255,107,61,.16),rgba(255,107,61,0));transform:rotate(18deg)}
.mast{position:absolute;left:0;right:0;top:0;height:120px;background:linear-gradient(180deg,rgba(5,7,16,.95),rgba(5,7,16,.72));border-bottom:4px solid #ff6b3d;display:flex;align-items:center;padding:0 72px;gap:26px}
.logo{width:76px;height:76px}
.word{font-family:'Anton',sans-serif;font-size:58px;letter-spacing:.045em;line-height:1}
.word span{color:#ff6b3d}
.badge{font-family:'Archivo Black',sans-serif;font-size:22px;letter-spacing:.14em;background:#ff6b3d;color:#070a16;padding:8px 16px;border-radius:6px;margin-left:8px}
.dbox{margin-left:auto;display:flex;align-items:center;gap:18px}.dw{text-align:right;font-size:26px;font-weight:700;letter-spacing:.16em;line-height:1.3;color:#b9c3e0}.dd{font-family:'Anton',sans-serif;font-size:58px;letter-spacing:.04em;background:#f2f4fb;color:#070a16;padding:4px 22px;border-radius:10px;line-height:1.15}.mdate{margin-left:auto;font-size:28px;font-weight:700;letter-spacing:.14em;color:#b9c3e0}
.foot{position:absolute;left:72px;right:72px;bottom:44px;display:flex;justify-content:space-between;align-items:center;font-size:24px;color:#8b97b8;letter-spacing:.05em}
.src{display:inline-flex;align-items:center;gap:14px;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.2);border-radius:10px;padding:12px 24px;font-size:26px;color:#dfe5f5}
.src b{font-family:'Archivo Black',sans-serif;color:#ff6b3d;letter-spacing:.14em;font-size:20px}
.art{position:absolute;right:72px;top:190px;width:720px;height:720px}
.fg{position:absolute;inset:0}
.col{position:absolute;left:72px;top:172px;width:1060px}
.sec{display:flex;align-items:center;gap:20px}
.sec .n{font-family:'Anton',sans-serif;font-size:64px;color:#070a16;background:#ff6b3d;width:92px;height:92px;display:flex;align-items:center;justify-content:center;border-radius:14px}
.sec .t{font-family:'Anton',sans-serif;font-size:50px;letter-spacing:.08em;color:#6fe3d2}
h1{font-family:'Anton',sans-serif;font-weight:400;text-transform:uppercase;font-size:104px;line-height:1.04;letter-spacing:.01em;margin-top:30px;text-shadow:0 6px 30px rgba(0,0,0,.5)}
h1 em{font-style:normal;color:#ff6b3d}
p.body{margin-top:28px;font-size:40px;line-height:1.36;color:#d3daee;width:1010px}
.stats{margin-top:34px;display:flex;gap:22px}
.chip{background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.16);border-radius:14px;padding:16px 24px}
.chip .v{font-family:'Archivo Black',sans-serif;font-size:50px;color:#6fe3d2;line-height:1.05}
.chip .v.o{color:#ff6b3d}
.chip .l{white-space:nowrap;font-size:23px;color:#9aa6c8;letter-spacing:.05em;margin-top:6px}
.price{font-family:'Archivo Black',sans-serif;font-size:158px;line-height:1;margin-top:22px;letter-spacing:-.02em}
.price small{font-size:56px;color:#6fe3d2;margin-left:22px;letter-spacing:0}
.bigtitle{position:absolute;left:72px;top:230px;font-family:'Anton',sans-serif;font-size:230px;line-height:.98;letter-spacing:.01em;text-transform:uppercase}
.bigtitle span{color:#ff6b3d}
.dpill{display:inline-block;font-family:'Anton',sans-serif;font-size:60px;letter-spacing:.05em;background:#f2f4fb;color:#070a16;padding:6px 26px;border-radius:12px;margin-bottom:18px}.sub{position:absolute;left:78px;top:770px;font-size:40px;color:#d3daee;font-weight:600}
.rows{position:absolute;left:72px;right:72px;top:310px;display:flex;flex-direction:column;gap:26px}
.row{display:flex;align-items:center;gap:34px;background:linear-gradient(90deg,rgba(255,107,61,.16),rgba(255,255,255,.04));border:1px solid rgba(255,255,255,.14);border-left:10px solid #ff6b3d;border-radius:16px;padding:28px 38px}
.row .k{font-family:'Anton',sans-serif;font-size:40px;letter-spacing:.08em;color:#6fe3d2;width:330px}
.row .t{font-size:46px;font-weight:800;line-height:1.16}
.h2{position:absolute;left:72px;top:170px;font-family:'Anton',sans-serif;font-size:110px;text-transform:uppercase;letter-spacing:.01em}
.h2 span{color:#ff6b3d}
.slist{position:absolute;left:72px;right:72px;top:330px;display:flex;flex-direction:column;gap:16px}
.sitem{display:flex;gap:26px;align-items:baseline;font-size:33px;border-bottom:1px solid rgba(255,255,255,.14);padding-bottom:14px}
.sitem .k{font-family:'Anton',sans-serif;color:#ff6b3d;width:290px;letter-spacing:.06em;font-size:30px}
.sitem .d{color:#9aa6c8;font-size:26px;margin-left:auto;white-space:nowrap}
.bye{position:absolute;left:72px;top:870px;font-family:'Anton',sans-serif;font-size:64px;letter-spacing:.03em;text-transform:uppercase}
.bye span{color:#6fe3d2}
@keyframes pop{0%{opacity:0;transform:scale(.6)}70%{opacity:1;transform:scale(1.06)}100%{opacity:1;transform:scale(1)}}
@keyframes press{0%,100%{transform:scale(1)}50%{transform:scale(.94)}}
.a-pop1{transform-box:fill-box;transform-origin:center;animation:pop .6s ease-out .3s both}
.a-pop2{transform-box:fill-box;transform-origin:center;animation:pop .6s ease-out .8s both}
.a-pop3{transform-box:fill-box;transform-origin:center;animation:pop .6s ease-out 1.3s both}
.a-press{transform-box:fill-box;transform-origin:center;animation:press 1.6s ease-in-out 2s infinite}
@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}
@keyframes fadein{from{opacity:0}to{opacity:1}}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.5}}
@keyframes floaty{0%,100%{transform:translateY(0)}50%{transform:translateY(-10px)}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes flow{to{stroke-dashoffset:-44}}
@keyframes ringfill{from{stroke-dasharray:0 1570.8}to{stroke-dasharray:1256.6 1570.8}}
.a-draw{stroke-dasharray:1;animation:draw 1.8s ease-out .3s both}
.a-fade{animation:fadein .8s ease-out 1.7s both}
.a-fade0{animation:fadein .8s ease-out .3s both}
.a-pulse{animation:pulse 2.6s ease-in-out infinite}
.a-float{animation:floaty 5s ease-in-out infinite}
.a-spin{transform-origin:360px 360px;animation:spin 60s linear infinite}
.a-flow{animation:flow 3s linear infinite}
.a-ring{animation:ringfill 1.8s ease-out .3s both}
.hidefg .fg{display:none}
.hidebg .bg,.hidebg .grid,.hidebg .slash,.hidebg .mast,.hidebg .foot,.hidebg .art{display:none}
"""

LOGO = """<svg class="logo" viewBox="0 0 100 100"><rect x="4" y="4" width="92" height="92" rx="20" fill="#ff6b3d"/><rect x="22" y="52" width="13" height="26" rx="3" fill="#070a16"/><rect x="43.5" y="38" width="13" height="40" rx="3" fill="#070a16"/><rect x="65" y="22" width="13" height="56" rx="3" fill="#070a16"/><circle cx="28.5" cy="30" r="8" fill="#070a16"/></svg>"""
GLOW = """<defs><filter id="g" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter><linearGradient id="og" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ff6b3d"/><stop offset="1" stop-color="#ffb347"/></linearGradient><linearGradient id="tg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6fe3d2" stop-opacity=".55"/><stop offset="1" stop-color="#6fe3d2" stop-opacity="0"/></linearGradient></defs>"""

ART_SCI = f"""<svg viewBox="0 0 720 720">{GLOW}<circle cx="360" cy="360" r="320" fill="rgba(111,227,210,.05)" stroke="rgba(255,255,255,.12)" stroke-width="2"/>
<g stroke-linecap="round" fill="none" stroke-width="22" filter="url(#g)"><path class="a-draw" pathLength="1" d="M240 60 C500 190 220 330 480 470 C600 535 360 620 360 670" stroke="#ff6b3d"/><path class="a-draw" pathLength="1" d="M480 60 C220 190 500 330 240 470 C120 535 360 620 360 670" stroke="#6fe3d2"/></g>
<g class="a-fade" stroke="#f2f4fb" stroke-width="9" stroke-linecap="round"><line x1="290" y1="96" x2="430" y2="96"/><line x1="330" y1="150" x2="390" y2="150"/><line x1="330" y1="262" x2="390" y2="262"/><line x1="285" y1="312" x2="435" y2="312"/><line x1="290" y1="372" x2="430" y2="372"/><line x1="330" y1="426" x2="390" y2="426"/><line x1="250" y1="510" x2="470" y2="510"/></g>
<g class="a-float" fill="url(#og)" filter="url(#g)"><circle cx="96" cy="210" r="26"/><circle cx="630" cy="250" r="20"/><circle cx="610" cy="560" r="30"/><circle cx="110" cy="520" r="18"/></g>
<g stroke="rgba(255,255,255,.35)" stroke-width="3"><line x1="96" y1="210" x2="290" y2="96"/><line x1="630" y1="250" x2="435" y2="312"/><line x1="610" y1="560" x2="470" y2="510"/><line x1="110" y1="520" x2="250" y2="510"/></g></svg>"""
ART_NET = f"""<svg viewBox="0 0 720 720">{GLOW}<circle cx="360" cy="360" r="320" fill="rgba(255,107,61,.05)" stroke="rgba(255,255,255,.12)" stroke-width="2"/>
<g fill="none" stroke="rgba(255,255,255,.3)" stroke-width="4"><circle cx="360" cy="360" r="210"/><ellipse cx="360" cy="360" rx="90" ry="210"/><ellipse cx="360" cy="360" rx="210" ry="78"/></g>
<g class="a-flow" stroke="#6fe3d2" stroke-width="7" stroke-dasharray="6 16" stroke-linecap="round" filter="url(#g)"><line x1="110" y1="140" x2="270" y2="280"/><line x1="610" y1="140" x2="450" y2="280"/><line x1="110" y1="580" x2="270" y2="440"/><line x1="610" y1="580" x2="450" y2="440"/></g>
<g fill="#0c1330" stroke="#6fe3d2" stroke-width="9"><rect x="50" y="80" width="120" height="120" rx="26"/><rect x="550" y="80" width="120" height="120" rx="26"/><rect x="50" y="520" width="120" height="120" rx="26"/><rect x="550" y="520" width="120" height="120" rx="26"/></g>
<g fill="#6fe3d2"><circle cx="110" cy="140" r="20"/><circle cx="610" cy="140" r="20"/><circle cx="110" cy="580" r="20"/><circle cx="610" cy="580" r="20"/></g>
<circle cx="360" cy="360" r="130" fill="#0c1330" stroke="url(#og)" stroke-width="18" filter="url(#g)"/><g class="a-pulse"><rect x="308" y="296" width="38" height="128" rx="10" fill="#ff6b3d"/><rect x="374" y="296" width="38" height="128" rx="10" fill="#ff6b3d"/></g></svg>"""
ART_INTRO = f"""<svg viewBox="0 0 720 720">{GLOW}<g fill="none"><circle cx="360" cy="360" r="320" stroke="rgba(255,255,255,.12)" stroke-width="3"/><circle class="a-spin" cx="360" cy="360" r="250" stroke="#ff6b3d" stroke-width="10" stroke-dasharray="4 26" stroke-linecap="round"/><circle cx="360" cy="360" r="170" stroke="rgba(111,227,210,.6)" stroke-width="4"/></g>
<g transform="translate(210 210) scale(3)" filter="url(#g)"><rect x="4" y="4" width="92" height="92" rx="20" fill="#ff6b3d"/><rect x="22" y="52" width="13" height="26" rx="3" fill="#070a16"/><rect x="43.5" y="38" width="13" height="40" rx="3" fill="#070a16"/><rect x="65" y="22" width="13" height="56" rx="3" fill="#070a16"/><circle cx="28.5" cy="30" r="8" fill="#070a16"/></g></svg>"""

ART_CTA = f"""<svg viewBox="0 0 720 720">{GLOW}
<g class="a-pop1"><g class="a-press"><rect x="60" y="70" width="600" height="170" rx="36" fill="url(#og)" filter="url(#g)"/><text x="360" y="185" text-anchor="middle" fill="#070a16" font-size="92" font-family="Anton" letter-spacing="5">SUBSCRIBE</text></g></g>
<g class="a-pop2"><rect x="60" y="280" width="600" height="170" rx="36" fill="#0c1330" stroke="#6fe3d2" stroke-width="8"/><g transform="translate(120 300) scale(5.2)" fill="#6fe3d2"><path d="M2 11h4v12H2z"/><path d="M8 23h10.5a2.5 2.5 0 0 0 2.4-1.8l2-7A2.5 2.5 0 0 0 20.5 11H15l.8-4.2A2.6 2.6 0 0 0 13.3 3.7L8 11z"/></g><text x="430" y="395" text-anchor="middle" fill="#f2f4fb" font-size="92" font-family="Anton" letter-spacing="5">LIKE</text></g>
<g class="a-pop3"><rect x="60" y="490" width="600" height="170" rx="36" fill="#0c1330" stroke="rgba(255,255,255,.35)" stroke-width="6"/><g transform="translate(118 508) scale(5.4)" fill="#ff6b3d"><path d="M12 3a6 6 0 0 0-6 6v5l-2 3v1h16v-1l-2-3V9a6 6 0 0 0-6-6z"/><circle cx="12" cy="21" r="2.2"/></g><text x="440" y="605" text-anchor="middle" fill="#f2f4fb" font-size="76" font-family="Anton" letter-spacing="4">ALERTS ON</text></g></svg>"""

def pcard(y, ini, name, title, stat, lab, col, cls):
    return f"""<g class="{cls}"><rect x="0" y="{y}" width="720" height="320" rx="28" fill="rgba(7,10,22,.62)" stroke="rgba(255,255,255,.16)" stroke-width="2"/>
<rect x="0" y="{y}" width="14" height="320" rx="7" fill="{col}"/>
<circle cx="132" cy="{y+160}" r="94" fill="none" stroke="{col}" stroke-width="10" filter="url(#g)"/><circle cx="132" cy="{y+160}" r="80" fill="#0c1330"/>
<text x="132" y="{y+190}" text-anchor="middle" fill="#f2f4fb" font-size="84" font-family="Anton" letter-spacing="3">{ini}</text>
<text x="262" y="{y+104}" fill="#f2f4fb" font-size="60" font-family="Anton" letter-spacing="2">{name}</text>
<text x="264" y="{y+146}" fill="#9aa6c8" font-size="27" font-family="Fira Sans" letter-spacing="2">{title}</text>
<text x="262" y="{y+232}" fill="{col}" font-size="60" font-family="Archivo Black">{stat}</text>
<text x="264" y="{y+274}" fill="#d3daee" font-size="26" font-family="Fira Sans">{lab}</text></g>"""
def icard(x, y, cls):
    return f"""<g class="{cls}"><rect x="{x}" y="{y}" width="300" height="92" rx="18" fill="#0c1330" stroke="#6fe3d2" stroke-width="4"/><circle cx="{x+46}" cy="{y+46}" r="24" fill="#ff6b3d"/><path d="M{x+34} {y+46} l9 10 l17 -20" fill="none" stroke="#070a16" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/><rect x="{x+86}" y="{y+28}" width="180" height="12" rx="6" fill="#f2f4fb"/><rect x="{x+86}" y="{y+54}" width="120" height="10" rx="5" fill="#9aa6c8"/></g>"""
ART_LAB = f"""<svg viewBox="0 0 720 720">{GLOW}<circle cx="360" cy="360" r="330" fill="rgba(111,227,210,.05)" stroke="rgba(255,255,255,.12)" stroke-width="2"/>
<g transform="translate(-40 150) scale(.62)"><g stroke-linecap="round" fill="none" stroke-width="26" filter="url(#g)"><path class="a-draw" pathLength="1" d="M240 60 C500 190 220 330 480 470 C600 535 360 620 360 670" stroke="#ff6b3d"/><path class="a-draw" pathLength="1" d="M480 60 C220 190 500 330 240 470 C120 535 360 620 360 670" stroke="#6fe3d2"/></g>
<g class="a-fade" stroke="#f2f4fb" stroke-width="11" stroke-linecap="round"><line x1="290" y1="96" x2="430" y2="96"/><line x1="330" y1="150" x2="390" y2="150"/><line x1="330" y1="262" x2="390" y2="262"/><line x1="285" y1="312" x2="435" y2="312"/><line x1="290" y1="372" x2="430" y2="372"/><line x1="330" y1="426" x2="390" y2="426"/><line x1="250" y1="510" x2="470" y2="510"/></g></g>
<g class="a-fade0"><path d="M428 404 L572 404 L608 520 Q618 556 580 556 L420 556 Q382 556 392 520 Z" fill="#6fe3d2" opacity=".85" filter="url(#g)"/>
<path d="M470 170 L470 262 L390 520 Q380 562 420 562 L580 562 Q620 562 610 520 L530 262 L530 170" fill="rgba(255,255,255,.05)" stroke="#f2f4fb" stroke-width="10" stroke-linejoin="round" stroke-linecap="round"/><rect x="452" y="150" width="96" height="22" rx="11" fill="#f2f4fb"/></g>
<g class="a-float" fill="#f2f4fb" opacity=".85"><circle cx="468" cy="470" r="12"/><circle cx="522" cy="440" r="9"/><circle cx="548" cy="500" r="14"/><circle cx="440" cy="520" r="8"/></g>
<g class="a-float" fill="url(#og)" filter="url(#g)"><circle cx="500" cy="112" r="16"/><circle cx="530" cy="70" r="11"/><circle cx="476" cy="52" r="8"/></g>""" + icard(30,40,"a-pop1") + icard(30,600,"a-pop2") + icard(390,600,"a-pop3") + "</svg>"

def rack(x, led):
    u = "".join(f'<rect x="{x+18}" y="{154+i*66}" width="164" height="48" rx="8" fill="rgba(255,255,255,.07)"/><g class="a-pulse"><circle cx="{x+40}" cy="{178+i*66}" r="8" fill="{led}"/><circle cx="{x+64}" cy="{178+i*66}" r="8" fill="{led}" opacity=".6"/></g><rect x="{x+92}" y="{172+i*66}" width="74" height="5" rx="2" fill="rgba(255,255,255,.3)"/><rect x="{x+92}" y="{183+i*66}" width="52" height="5" rx="2" fill="rgba(255,255,255,.2)"/>' for i in range(7))
    return f'<rect x="{x}" y="130" width="200" height="500" rx="18" fill="#0c1330" stroke="rgba(255,255,255,.35)" stroke-width="5"/>{u}'
SERVERS_BASE = f"""<svg viewBox="0 0 720 720">{GLOW}
<g class="a-flow" stroke="#6fe3d2" stroke-width="6" stroke-dasharray="6 16" stroke-linecap="round" fill="none"><path d="M360 84 L140 130"/><path d="M360 84 L360 130"/><path d="M360 84 L580 130"/></g>
<g fill="none" stroke="#6fe3d2" stroke-width="6"><circle cx="360" cy="50" r="40" fill="#0c1330"/><ellipse cx="360" cy="50" rx="17" ry="40"/><line x1="320" y1="50" x2="400" y2="50"/></g>
<g class="a-fade0">""" + rack(40,"#6fe3d2") + rack(260,"#ff6b3d") + rack(480,"#6fe3d2") + f"""</g>
<g class="a-pop2"><circle cx="360" cy="380" r="118" fill="#0c1330" stroke="url(#og)" stroke-width="18" filter="url(#g)"/><g class="a-pulse"><rect x="312" y="322" width="36" height="116" rx="10" fill="#ff6b3d"/><rect x="372" y="322" width="36" height="116" rx="10" fill="#ff6b3d"/></g></g>"""

def chart(M):
    CL = M["closes"]; vals = [float(v) for _, v in CL]
    lo, hi = min(vals), max(vals); pad = (hi - lo) * 0.18 or 1.0; lo -= pad; hi += pad
    col = "#6fe3d2" if M.get("up", True) else "#ff5c5c"
    x0, x1, y0, y1 = 70, 670, 120, 560
    n = max(1, len(CL) - 1)
    pts = [(x0 + (x1 - x0) * i / n, y1 - (v - lo) / (hi - lo) * (y1 - y0)) for i, v in enumerate(vals)]
    line = " ".join(f"{x:.0f},{y:.0f}" for x, y in pts); area = f"{x0},{y1} " + line + f" {x1},{y1}"
    ticks = [lo + (hi - lo) * k / 3 for k in range(4)]
    g = "".join(f'<line x1="{x0}" y1="{y1-(t-lo)/(hi-lo)*(y1-y0):.0f}" x2="{x1}" y2="{y1-(t-lo)/(hi-lo)*(y1-y0):.0f}" stroke="rgba(255,255,255,.12)" stroke-width="2"/><text x="{x0-12}" y="{y1-(t-lo)/(hi-lo)*(y1-y0)+8:.0f}" fill="#9aa6c8" font-size="22" text-anchor="end" font-family="Fira Sans">{t:.0f}</text>' for t in ticks)
    lab = "".join(f'<text x="{x:.0f}" y="{y1+38}" fill="#9aa6c8" font-size="22" text-anchor="middle" font-family="Fira Sans">{E(d)}</text>' for (d, _), (x, _y) in zip(CL, pts))
    dots = "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="7" fill="#070a16" stroke="{col}" stroke-width="4"/>' for x, y in pts[:-1])
    lx, ly = pts[-1]
    return f"""<svg viewBox="0 0 720 720">{GLOW}<rect x="0" y="40" width="720" height="640" rx="28" fill="rgba(7,10,22,.55)" stroke="rgba(255,255,255,.14)" stroke-width="2"/>
<text x="40" y="92" fill="#f2f4fb" font-size="30" font-family="Archivo Black">{E(M.get("chart_title","ANT  ·  DAILY CLOSE (USD)"))}</text>{g}{lab}
<polygon class="a-fade" points="{area}" fill="{col}" fill-opacity=".18"/><polyline class="a-draw" pathLength="1" points="{line}" fill="none" stroke="{col}" stroke-width="8" stroke-linejoin="round" stroke-linecap="round" filter="url(#g)"/><g class="a-fade">{dots}</g>
<g class="a-fade"><circle class="a-pulse" cx="{lx:.0f}" cy="{ly:.0f}" r="16" fill="#ff6b3d" filter="url(#g)"/><rect x="{lx-190:.0f}" y="{ly-26:.0f}" width="150" height="52" rx="10" fill="#ff6b3d"/><text x="{lx-115:.0f}" y="{ly+11:.0f}" fill="#070a16" font-size="30" text-anchor="middle" font-family="Archivo Black">{vals[-1]:.2f}</text></g>
<text x="40" y="650" fill="#9aa6c8" font-size="22" font-family="Fira Sans">{E(M.get("chart_note",""))}</text></svg>"""

def art_ring(S):
    r = S.get("ring", {}); val = str(r.get("value", "")); pct = 0.8
    try: pct = max(0.02, min(1.0, float(val.strip("%+ ")) / 100.0))
    except Exception: pass
    full = 1570.8; fill = full * pct
    return f"""<svg viewBox="0 0 720 720">{GLOW}<style>@keyframes rf{{from{{stroke-dasharray:0 {full}}}to{{stroke-dasharray:{fill:.1f} {full}}}}}.rr{{animation:rf 1.8s ease-out .3s both}}</style><circle cx="360" cy="360" r="250" fill="none" stroke="rgba(255,255,255,.10)" stroke-width="64"/>
<circle cx="360" cy="360" r="250" fill="none" stroke="url(#og)" stroke-width="64" stroke-linecap="round" class="rr" stroke-dasharray="{fill:.1f} {full}" transform="rotate(-90 360 360)" filter="url(#g)"/>
<text class="a-fade" x="360" y="395" text-anchor="middle" fill="#f2f4fb" font-size="{190 if len(val) <= 3 else 130}" font-family="Archivo Black">{E(val)}</text><text x="360" y="455" text-anchor="middle" fill="#9aa6c8" font-size="30" font-family="Fira Sans" letter-spacing="4">{E(r.get("label","")).upper()}</text></svg>"""

def art_people(S):
    cols = ["#ff6b3d", "#6fe3d2"]; out = f'<svg viewBox="0 0 720 720">{GLOW}'
    for i, p in enumerate(S.get("people", [])[:2]):
        out += pcard(20 + 360 * i, E(p.get("initials","")), E(p.get("name","")).upper(), E(p.get("title","")).upper(), E(p.get("stat","")), E(p.get("label","")), cols[i], f"a-pop{i+1}")
    return out + "</svg>"

def art_servers(S):
    lab = E(S.get("art_label", "")).upper()
    plate = f'<g class="a-fade"><rect x="110" y="652" width="500" height="60" rx="14" fill="#ff6b3d"/><text x="360" y="696" text-anchor="middle" fill="#070a16" font-size="40" font-family="Anton" letter-spacing="4">{lab}</text></g>' if lab else ""
    return SERVERS_BASE + plate + "</svg>"

ARTS = {"people": art_people, "ring": art_ring, "servers": art_servers,
        "lab": lambda S: ART_LAB, "dna": lambda S: ART_SCI, "network": lambda S: ART_NET}

ED = C.get("edition", "DAILY").upper()
def page(fg, art="", src="", idx=""):
    foot_l = f'<span class="src"><b>SOURCE</b>{E(src)}</span>' if src else f'<span>Independent {ED.lower()} briefing. Not affiliated with Anthropic.</span>'
    return f"""<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="bg"></div><div class="grid"></div><div class="slash"></div>
<div class="mast">{LOGO}<div class="word">ANTHROPIC <span>{ED} NEWS</span></div><div class="badge">{ED}</div><div class="dbox"><div class="dw">{E(C["weekday"]).upper()}</div><div class="dd">{E(C["date_short"]).upper()}</div></div></div>
<div class="art">{art}</div><div class="fg">{fg}</div>
<div class="foot">{foot_l}<span>@NoCodingAILab  ·  {E(C["date_foot"])} edition{('  ·  ' + idx) if idx else ''}</span></div></body></html>"""

def sec(n, t): return f'<div class="sec"><div class="n">{n}</div><div class="t">{E(t).upper()}</div></div>'
def chips(items):
    out = '<div class="stats">'
    for k, it in enumerate(items[:3]): out += f'<div class="chip"><div class="v {"o" if k % 2 == 0 else ""}">{E(it[0])}</div><div class="l">{E(it[1])}</div></div>'
    return out + '</div>'

def build_scenes():
    M = C["market"]; S = C["sections"]; sc = []
    sc.append(page(f'<div class="bigtitle">Anthropic<br><span>{ED.title()} News</span></div><div class="sub"><span class="dpill">{E(C["date_long"]).upper()}</span><br>{E(C.get("tagline","Markets, leadership, headlines and rivals"))}</div>', ART_INTRO))
    chg_col = "#6fe3d2" if M.get("up", True) else "#ff5c5c"
    sc.append(page(f'<div class="col">{sec(1,"MARKET AND FILINGS")}<div class="price">{E(M["price"])}<small style="color:{chg_col}">{E(M["change"])}</small></div>' + chips(M.get("chips", []))
        + f'<p class="body" style="font-size:34px">{E(M.get("note",""))}</p></div>', chart(M), M.get("source",""), "1 / 5"))
    rows = "".join(f'<div class="row"><div class="k">{E(k).upper()}</div><div class="t">{E(t)}</div></div>' for k, t in C["glance"][:3])
    sc.append(page(f'<div class="h2">{"Today" if ED == "DAILY" else "The week"} <span>at a glance</span></div><div class="rows">{rows}</div>', idx="2 / 5"))
    for n, s in enumerate(S[:3]):
        hl = E(s["headline"]) + (f' <em>{E(s["accent"])}</em>' if s.get("accent") else "")
        size = "" if len(s["headline"] + s.get("accent","")) <= 34 else ' style="font-size:84px"'
        art = ARTS.get(s.get("art","network"), ARTS["network"])(s)
        sc.append(page(f'<div class="col">{sec(n+3, s["label"])}<h1{size}>{hl}</h1><p class="body">{E(s["body"])}</p>' + chips(s.get("chips", [])) + '</div>', art, s.get("source",""), f"{n+3} / 5"))
    items = "".join(f'<div class="sitem"><span class="k">{E(a).upper()}</span><span>{E(b)}</span><span class="d">{E(c)}</span></div>' for a, b, c in C["sources"][:7])
    sc.append(page(f'<div class="h2">Sources</div><div class="slist">{items}</div><div class="bye">That\'s the briefing.</div>'))
    sc.append(page('<div class="col"><div class="sec"><div class="t" style="color:#ff6b3d">BEFORE YOU GO</div></div><h1>Subscribe <em>&amp; like</em></h1><p class="body">We bring you Anthropic breaking news, market moves and rival updates every day. Subscribe, tap like, and turn on alerts so you never miss a briefing.</p>' + chips([("DAILY","new briefing every morning"),("WEEKLY","deep dive every Sunday")]) + '</div>', ART_CTA))
    return sc

MODEL_URLS = {"kokoro-v1.0.onnx": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx",
              "voices-v1.0.bin": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin"}
def tts(lines):
    import numpy as np, soundfile as sf
    from kokoro_onnx import Kokoro
    mdir = os.environ.get("KOKORO_DIR", os.path.join(os.path.expanduser("~"), ".cache", "kokoro")); os.makedirs(mdir, exist_ok=True)
    for name, url in MODEL_URLS.items():
        p = os.path.join(mdir, name)
        if not os.path.exists(p) or os.path.getsize(p) < 1_000_000:
            subprocess.run(["curl", "-sL", "--fail", "-m", "600", "-o", p + ".part", url], check=True); os.replace(p + ".part", p)
    k = Kokoro(os.path.join(mdir, "kokoro-v1.0.onnx"), os.path.join(mdir, "voices-v1.0.bin"))
    voice = (k.get_voice_style("am_puck") * 0.6 + k.get_voice_style("am_liam") * 0.4).astype(np.float32)
    eq = "highpass=f=90,equalizer=f=260:t=q:w=1.2:g=-4,equalizer=f=3200:t=q:w=1.0:g=2.5,treble=g=4:f=7000,acompressor=threshold=-18dB:ratio=3:attack=5:release=80"
    durs = []
    for i, t in enumerate(lines):
        a, sr = k.create(t, voice=voice, speed=1.1, lang="en-us")
        raw = os.path.join(WORK, f"raw{i}.wav"); sf.write(raw, a, sr)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", eq, os.path.join(WORK, f"n{i}.wav")], check=True)
        durs.append(len(a) / sr)
    return durs

ART_IDX = {0, 1, 3, 4, 5, 7}
def shots_and_film(scenes, durs):
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": W, "height": H})
        for i, html in enumerate(scenes):
            pg.set_content(html); pg.wait_for_timeout(200)
            pg.evaluate("document.body.className='hidefg'"); pg.screenshot(path=os.path.join(WORK, f"bg{i}.png"))
            pg.evaluate("document.body.className='hidebg'"); pg.screenshot(path=os.path.join(WORK, f"fg{i}.png"), omit_background=True)
            pg.evaluate("document.body.className=''"); pg.evaluate("document.getAnimations().forEach(a=>{a.pause();a.currentTime=6000})")
            pg.screenshot(path=os.path.join(OUTDIR, f"check_scene{i}.jpg"), type="jpeg", quality=80)
            if i in ART_IDX:
                d = os.path.join(WORK, f"art{i}"); os.makedirs(d, exist_ok=True)
                pg.evaluate("document.body.className='hidefg'")
                for kf in range(int(durs[i] * FPS)):
                    pg.evaluate(f"document.getAnimations().forEach(a=>{{a.currentTime={kf*1000/FPS}}})")
                    pg.screenshot(path=os.path.join(d, f"{kf:05d}.jpg"), type="jpeg", quality=95, clip={"x": 1128, "y": 190, "width": 720, "height": 720})
        b.close()

def render(durs):
    total = sum(durs); off = 0.0; parts = []; bar = os.path.join(WORK, "bar.png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"color=c=0xff6b3d:s={W}x12", "-frames:v", "1", bar], check=True)
    for i, d in enumerate(durs):
        tmp = os.path.join(WORK, f"tmp_s{i}.mp4"); fin = os.path.join(WORK, f"s{i}.mp4")
        extra = ["-framerate", str(FPS), "-i", os.path.join(WORK, f"art{i}", "%05d.jpg")] if i in ART_IDX else []
        base = "[b0][3:v]overlay=x=1128:y=190[b];" if i in ART_IDX else "[b0]null[b];"
        fc = (f"[0:v]loop=-1:1,trim=duration={d},setpts=PTS-STARTPTS,fps={FPS}[b0];" + base +
              f"[1:v]format=rgba,loop=-1:1,trim=duration={d},setpts=PTS-STARTPTS,fade=in:st=0.2:d=0.5:alpha=1[f];"
              f"[2:v]loop=-1:1,trim=duration={d},setpts=PTS-STARTPTS[p];[b][f]overlay=x=0:y=0[v1];"
              f"[v1][p]overlay=x='-W+W*({off}+t)/{total}':y=H-12,fade=in:st=0:d=0.25,fade=out:st={d-0.25}:d=0.25,format=yuv420p[v]")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(WORK, f"bg{i}.png"), "-framerate", str(FPS), "-i", os.path.join(WORK, f"fg{i}.png"),
                        "-framerate", str(FPS), "-i", bar, *extra, "-filter_complex", fc, "-map", "[v]", "-r", str(FPS), "-t", str(d),
                        "-c:v", "libx264", "-crf", "21", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], check=True)
        os.replace(tmp, fin); parts.append(fin); off += d
    lst = os.path.join(WORK, "parts.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    joined = os.path.join(WORK, "joined.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined], check=True)
    ins = []; fl = []
    for i, d in enumerate(durs):
        ins += ["-i", os.path.join(WORK, f"n{i}.wav")]
        fl.append(f"[{i}:a]aresample=44100,adelay=500:all=1,apad,atrim=duration={d},asetpts=PTS-STARTPTS[a{i}]")
    fl.append("".join(f"[a{i}]" for i in range(len(durs))) + f"concat=n={len(durs)}:v=0:a=1,loudnorm=I=-16:TP=-1.5[a]")
    nar = os.path.join(WORK, "narration.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", ";".join(fl), "-map", "[a]", "-ac", "2", nar], check=True)
    tmp = os.path.join(WORK, "tmp_out.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", joined, "-i", nar, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, os.path.join(OUTDIR, "video.mp4"))

def thumbnail():
    M = C["market"]; vals = [float(v) for _, v in M["closes"]]; lo, hi = min(vals), max(vals); pad = (hi - lo) * 0.15 or 1; lo -= pad; hi += pad
    col = "#16c784" if M.get("up", True) else "#ea3943"; arrow = "▲" if M.get("up", True) else "▼"
    x0, x1, y0, y1 = 40, 600, 40, 300; n = max(1, len(vals) - 1)
    pts = [(x0 + (x1 - x0) * i / n, y1 - (v - lo) / (hi - lo) * (y1 - y0)) for i, v in enumerate(vals)]
    line = " ".join(f"{x:.0f},{y:.0f}" for x, y in pts); area = f"{x0},{y1+40} {line} {x1},{y1+40}"
    hook = E(C.get("thumb_hook", "")).upper(); hs = 82 if len(hook) <= 26 else (66 if len(hook) <= 34 else 54)
    html = f"""<html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1280px;height:720px;overflow:hidden;font-family:'Fira Sans',sans-serif;color:#f2f4fb;background:radial-gradient(900px 600px at 85% 20%,#2a3f95 0%,rgba(42,63,149,0) 62%),radial-gradient(700px 520px at 0% 100%,#7a2b33 0%,rgba(122,43,51,0) 60%),linear-gradient(135deg,#060914,#0c1330 55%,#060914)}}
.mast{{position:absolute;left:0;right:0;top:0;height:104px;background:rgba(4,6,14,.92);border-bottom:6px solid #ff6b3d;display:flex;align-items:center;padding:0 44px;gap:20px}}
.word{{font-family:'Anton';font-size:62px;letter-spacing:.04em}} .word span{{color:#ff6b3d}}
.date{{position:absolute;left:44px;top:146px;background:#f2f4fb;color:#060914;border-radius:22px;padding:6px 34px 14px;box-shadow:0 18px 50px rgba(0,0,0,.55);transform:rotate(-2deg)}}
.date .d{{font-family:'Anton';font-size:196px;line-height:1.04;letter-spacing:.01em;white-space:nowrap}}
.date .y{{font-family:'Archivo Black';font-size:46px;letter-spacing:.12em;display:flex;justify-content:space-between;gap:40px;margin-top:-6px}}
.date .y b{{color:#ff6b3d}}
.right{{position:absolute;left:740px;top:136px;width:500px}}
.tick{{font-family:'Archivo Black';font-size:40px;letter-spacing:.08em;color:#6fe3d2}}
.price{{font-family:'Archivo Black';font-size:100px;line-height:1.05;letter-spacing:-.02em;text-shadow:0 8px 30px rgba(0,0,0,.6)}}
.chg{{display:inline-block;font-family:'Archivo Black';font-size:50px;background:{col};color:#04140c;border-radius:14px;padding:2px 22px;margin-top:8px}}
.hook{{position:absolute;left:44px;right:44px;bottom:38px;background:#ff6b3d;color:#060914;border-radius:18px;padding:10px 30px;font-family:'Anton';font-size:{hs}px;letter-spacing:.02em;white-space:nowrap;text-align:center;overflow:hidden}}
svg.ch{{position:absolute;left:700px;top:330px;width:560px;height:300px;opacity:.95}}
</style></head><body>
<svg class="ch" viewBox="0 0 640 340"><polygon points="{area}" fill="{col}" opacity=".22"/><polyline points="{line}" fill="none" stroke="{col}" stroke-width="12" stroke-linejoin="round" stroke-linecap="round"/><circle cx="{pts[-1][0]:.0f}" cy="{pts[-1][1]:.0f}" r="20" fill="#f2f4fb" stroke="{col}" stroke-width="10"/></svg>
<div class="mast"><svg width="68" height="68" viewBox="0 0 100 100"><rect x="4" y="4" width="92" height="92" rx="20" fill="#ff6b3d"/><rect x="22" y="52" width="13" height="26" rx="3" fill="#070a16"/><rect x="43.5" y="38" width="13" height="40" rx="3" fill="#070a16"/><rect x="65" y="22" width="13" height="56" rx="3" fill="#070a16"/><circle cx="28.5" cy="30" r="8" fill="#070a16"/></svg><div class="word">ANTHROPIC <span>{ED} NEWS</span></div></div>
<div class="date"><div class="d">{E(C["thumb_date"]).upper()}</div><div class="y"><span>{E(C["weekday"]).upper()}</span><b>{E(C["year"])}</b></div></div>
<div class="right"><div class="tick">ANT · NASDAQ</div><div class="price">{E(M["price"])}</div><div class="chg">{arrow} {E(M["change"]).lstrip("+-")}</div></div>
<div class="hook">{hook}</div></body></html>"""
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1280, "height": 720}); pg.set_content(html); pg.wait_for_timeout(300)
        pg.screenshot(path=os.path.join(OUTDIR, "thumb.png")); b.close()

if __name__ == "__main__":
    assert len(C["narration"]) == 8, "narration must have exactly 8 lines (intro, market, glance, 3 sections, sources, call to action)"
    scenes = build_scenes()
    adur = tts(C["narration"])
    durs = [round((a + 1.3) * FPS) / FPS for a in adur]
    shots_and_film(scenes, durs); render(durs); thumbnail()
    marks = []; t = 0.0
    for d in durs: marks.append(f"{int(t)//60:02d}:{int(t)%60:02d}"); t += d
    json.dump({"duration": round(sum(durs), 1), "chapters": marks}, open(os.path.join(OUTDIR, "info.json"), "w"))
    print("OK", os.path.join(OUTDIR, "video.mp4"), round(sum(durs), 1), marks)
