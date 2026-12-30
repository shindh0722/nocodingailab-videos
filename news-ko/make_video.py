"""오늘의 앤트로픽(ANT) 뉴스 video builder, scene list edition (Korean, DAILY or WEEKLY).
Usage: python make_video.py content.json outdir   |   python make_video.py --stats content.json   (see README.md)"""
import hashlib, subprocess, os, re, sys, json, html as _html
import datetime as _dt
from playwright.sync_api import sync_playwright

W, H, FPS = 1920, 1080, 30
STATS = sys.argv[1] == "--stats"
C = json.load(open(sys.argv[2 if STATS else 1], encoding="utf-8"))
OUTDIR = os.path.abspath("/tmp/ant-stats" if STATS else sys.argv[2]); os.makedirs(OUTDIR, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(OUTDIR, "work"); os.makedirs(WORK, exist_ok=True)
import glob as _glob
_x = sorted(_glob.glob("/opt/pw-browsers/chromium_headless_shell-*/*/chrome-headless-shell.real") + _glob.glob("/opt/pw-browsers/chromium_headless_shell-*/*/chrome-headless-shell") + _glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))
BROWSER = {"executable_path": _x[0]} if _x else {}
CACHE = os.environ.get("ANT_CACHE", os.path.join(os.path.expanduser("~"), ".cache", "ant-news-ko"))
WEEKLY = C.get("edition", "DAILY").upper() == "WEEKLY"
SHOW = "주간" if WEEKLY else "오늘의"
def E(s): return _html.escape(str(s), quote=False)

CSS = """
*{box-sizing:border-box;margin:0;padding:0;word-break:keep-all}
h1{line-height:1.16!important}
html,body{width:1920px;height:1080px;background:transparent;font-family:'Fira Sans','Pretendard',sans-serif;color:#f2f4fb;overflow:hidden}
.bg{position:absolute;inset:0;background:radial-gradient(1100px 800px at 80% 30%,#23357a 0%,rgba(35,53,122,0) 62%),radial-gradient(900px 700px at 0% 100%,#5a2330 0%,rgba(90,35,48,0) 60%),linear-gradient(135deg,#070a16 0%,#0c1330 55%,#070a16 100%)}
.grid{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.04) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.04) 1px,transparent 1px);background-size:64px 64px;mask-image:radial-gradient(circle at 76% 50%,#000 0%,transparent 68%)}
.slash{position:absolute;right:-120px;top:-200px;width:520px;height:1500px;background:linear-gradient(180deg,rgba(255,107,61,.16),rgba(255,107,61,0));transform:rotate(18deg)}
.mast{position:absolute;left:0;right:0;top:0;height:120px;background:linear-gradient(180deg,rgba(5,7,16,.95),rgba(5,7,16,.72));border-bottom:4px solid #ff6b3d;display:flex;align-items:center;padding:0 72px;gap:26px}
.logo{width:76px;height:76px}
.word{font-family:'Anton','Black Han Sans',sans-serif;font-size:58px;letter-spacing:.045em;line-height:1}
.word span{color:#ff6b3d}
.badge{font-family:'Archivo Black','Black Han Sans',sans-serif;font-size:22px;letter-spacing:.14em;background:#ff6b3d;color:#070a16;padding:8px 16px;border-radius:6px;margin-left:8px}
.dbox{margin-left:auto;display:flex;align-items:center;gap:18px}.dw{text-align:right;font-size:26px;font-weight:700;letter-spacing:.16em;line-height:1.3;color:#b9c3e0}.dd{font-family:'Anton','Black Han Sans',sans-serif;font-size:58px;letter-spacing:.04em;background:#f2f4fb;color:#070a16;padding:4px 22px;border-radius:10px;line-height:1.15}.mdate{margin-left:auto;font-size:28px;font-weight:700;letter-spacing:.14em;color:#b9c3e0}
.foot{position:absolute;left:72px;right:72px;bottom:44px;display:flex;justify-content:space-between;align-items:center;font-size:24px;color:#8b97b8;letter-spacing:.05em}
.src{display:inline-flex;align-items:center;gap:14px;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.2);border-radius:10px;padding:12px 24px;font-size:26px;color:#dfe5f5}
.src b{font-family:'Archivo Black','Black Han Sans',sans-serif;color:#ff6b3d;letter-spacing:.14em;font-size:20px}
.art{position:absolute;right:72px;top:190px;width:720px;height:720px}
.fg{position:absolute;inset:0}
.col{position:absolute;left:72px;top:172px;width:1060px}
.sec{display:flex;align-items:center;gap:20px}
.sec .n{font-family:'Anton','Black Han Sans',sans-serif;font-size:64px;color:#070a16;background:#ff6b3d;width:92px;height:92px;display:flex;align-items:center;justify-content:center;border-radius:14px}
.sec .t{font-family:'Anton','Black Han Sans',sans-serif;font-size:50px;letter-spacing:.08em;color:#6fe3d2}
h1{font-family:'Anton','Black Han Sans',sans-serif;font-weight:400;text-transform:uppercase;font-size:104px;line-height:1.04;letter-spacing:.01em;margin-top:30px;text-shadow:0 6px 30px rgba(0,0,0,.5)}
h1 em{font-style:normal;color:#ff6b3d}
p.body{margin-top:28px;font-size:40px;line-height:1.36;color:#d3daee;width:1010px}
.stats{margin-top:34px;display:flex;gap:22px}
.chip{background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.16);border-radius:14px;padding:16px 24px}
.chip .v{font-family:'Archivo Black','Black Han Sans',sans-serif;font-size:50px;color:#6fe3d2;line-height:1.05}
.chip .v.o{color:#ff6b3d}
.chip .l{white-space:nowrap;font-size:23px;color:#9aa6c8;letter-spacing:.05em;margin-top:6px}
.price{font-family:'Archivo Black','Black Han Sans',sans-serif;font-size:158px;line-height:1;margin-top:22px;letter-spacing:-.02em}
.price small{font-size:56px;color:#6fe3d2;margin-left:22px;letter-spacing:0}
.bigtitle{position:absolute;left:72px;top:230px;font-family:'Anton','Black Han Sans',sans-serif;font-size:200px;line-height:1.12;letter-spacing:.01em;text-transform:uppercase}
.bigtitle span{color:#ff6b3d}
.dpill{display:inline-block;font-family:'Anton','Black Han Sans',sans-serif;font-size:60px;letter-spacing:.05em;background:#f2f4fb;color:#070a16;padding:6px 26px;border-radius:12px;margin-bottom:18px}.sub{position:absolute;left:78px;top:770px;font-size:40px;color:#d3daee;font-weight:600}
.rows{position:absolute;left:72px;right:72px;top:310px;display:flex;flex-direction:column;gap:26px}
.row{display:flex;align-items:center;gap:34px;background:linear-gradient(90deg,rgba(255,107,61,.16),rgba(255,255,255,.04));border:1px solid rgba(255,255,255,.14);border-left:10px solid #ff6b3d;border-radius:16px;padding:28px 38px}
.row .k{font-family:'Anton','Black Han Sans',sans-serif;font-size:40px;letter-spacing:.08em;color:#6fe3d2;width:330px}
.row .t{font-size:46px;font-weight:800;line-height:1.16}
.h2{position:absolute;left:72px;top:170px;font-family:'Anton','Black Han Sans',sans-serif;font-size:110px;text-transform:uppercase;letter-spacing:.01em}
.h2 span{color:#ff6b3d}
.slist{position:absolute;left:72px;right:72px;top:330px;display:flex;flex-direction:column;gap:16px}
.sitem{display:flex;gap:26px;align-items:baseline;font-size:33px;border-bottom:1px solid rgba(255,255,255,.14);padding-bottom:14px}
.sitem .k{font-family:'Anton','Black Han Sans',sans-serif;color:#ff6b3d;width:290px;letter-spacing:.06em;font-size:30px}
.sitem .d{color:#9aa6c8;font-size:26px;margin-left:auto;white-space:nowrap}
.pt{margin-top:34px;width:1030px;display:flex;flex-direction:column;gap:20px}
.pr{display:grid;grid-template-columns:270px 300px 1fr;align-items:center;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.15);border-left:10px solid #ff6b3d;border-radius:16px;padding:24px 28px}
.pr .p{font-family:'Black Han Sans';font-size:46px;line-height:1.1}.pr small{display:block;font-family:'Fira Sans','Pretendard';font-size:23px;font-weight:400;color:#9aa6c8;letter-spacing:0;margin-top:8px}
.pr .c{font-family:'Archivo Black','Black Han Sans',sans-serif;font-size:58px;line-height:1.05}.pr .x{font-size:29px;line-height:1.5;color:#f2f4fb;font-weight:600}.pr .x i{font-style:normal;color:#9aa6c8;font-weight:400;display:inline-block;width:128px}
.bd{position:absolute;left:72px;right:72px;top:318px;display:flex;flex-direction:column;gap:18px}
.bi{display:grid;grid-template-columns:86px 220px 1fr 190px;gap:26px;align-items:center;height:142px;border-radius:18px;padding:0 34px;background:rgba(255,255,255,.06);border:2px solid rgba(255,255,255,.13)}
.bi .no{font-family:'Archivo Black';font-size:58px;color:#ff6b3d}.bi .k{font-family:'Black Han Sans';font-size:40px;color:#6fe3d2}.bi .t{font-size:47px;font-weight:800;line-height:1.18}.bi .w{font-size:30px;color:#b9c3e0;text-align:right}
.bi.on{background:#ff6b3d;border-color:#ffb347;box-shadow:0 10px 50px rgba(255,107,61,.45)}.bi.on *{color:#070a16!important}
.bi.next{opacity:.62}
.h2.up{top:150px}
.wb{margin-top:26px;width:1020px;display:flex;gap:22px;font-size:36px;line-height:1.4;color:#e4e9f7}.wb b{flex:0 0 130px;height:50px;border-radius:10px;font-family:'Black Han Sans';font-weight:400;font-size:29px;display:flex;align-items:center;justify-content:center;color:#070a16;background:#6fe3d2}.wb b.o{background:#ff6b3d}
.cal{position:absolute;left:72px;right:72px;top:318px;display:flex;flex-direction:column;gap:14px}
.ci{display:grid;grid-template-columns:270px 1fr;gap:36px;align-items:center;height:116px;border-radius:16px;padding:0 34px;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.15)}
.ci .d{font-family:'Black Han Sans';font-size:50px;color:#ff6b3d}.ci .t{font-size:42px;font-weight:800;line-height:1.15}.ci .t small{font-size:29px;font-weight:400;color:#b9c3e0;margin-left:18px}
.bye{position:absolute;left:72px;top:870px;font-family:'Anton','Black Han Sans',sans-serif;font-size:64px;letter-spacing:.03em;text-transform:uppercase}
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
<g class="a-pop1"><g class="a-press"><rect x="60" y="70" width="600" height="170" rx="36" fill="url(#og)" filter="url(#g)"/><text x="360" y="185" text-anchor="middle" fill="#070a16" font-size="92" font-family="Anton, Black Han Sans" letter-spacing="5">구독</text></g></g>
<g class="a-pop2"><rect x="60" y="280" width="600" height="170" rx="36" fill="#0c1330" stroke="#6fe3d2" stroke-width="8"/><g transform="translate(120 300) scale(5.2)" fill="#6fe3d2"><path d="M2 11h4v12H2z"/><path d="M8 23h10.5a2.5 2.5 0 0 0 2.4-1.8l2-7A2.5 2.5 0 0 0 20.5 11H15l.8-4.2A2.6 2.6 0 0 0 13.3 3.7L8 11z"/></g><text x="430" y="395" text-anchor="middle" fill="#f2f4fb" font-size="92" font-family="Anton, Black Han Sans" letter-spacing="5">좋아요</text></g>
<g class="a-pop3"><rect x="60" y="490" width="600" height="170" rx="36" fill="#0c1330" stroke="rgba(255,255,255,.35)" stroke-width="6"/><g transform="translate(118 508) scale(5.4)" fill="#ff6b3d"><path d="M12 3a6 6 0 0 0-6 6v5l-2 3v1h16v-1l-2-3V9a6 6 0 0 0-6-6z"/><circle cx="12" cy="21" r="2.2"/></g><text x="440" y="605" text-anchor="middle" fill="#f2f4fb" font-size="76" font-family="Anton, Black Han Sans" letter-spacing="4">알림 설정</text></g></svg>"""

def pcard(y, ini, name, title, stat, lab, col, cls):
    return f"""<g class="{cls}"><rect x="0" y="{y}" width="720" height="320" rx="28" fill="rgba(7,10,22,.62)" stroke="rgba(255,255,255,.16)" stroke-width="2"/>
<rect x="0" y="{y}" width="14" height="320" rx="7" fill="{col}"/>
<circle cx="132" cy="{y+160}" r="94" fill="none" stroke="{col}" stroke-width="10" filter="url(#g)"/><circle cx="132" cy="{y+160}" r="80" fill="#0c1330"/>
<text x="132" y="{y+190}" text-anchor="middle" fill="#f2f4fb" font-size="84" font-family="Anton, Black Han Sans" letter-spacing="3">{ini}</text>
<text x="262" y="{y+104}" fill="#f2f4fb" font-size="60" font-family="Anton, Black Han Sans" letter-spacing="2">{name}</text>
<text x="264" y="{y+146}" fill="#9aa6c8" font-size="27" font-family="Fira Sans, Pretendard" letter-spacing="2">{title}</text>
<text x="262" y="{y+232}" fill="{col}" font-size="60" font-family="Archivo Black, Black Han Sans">{stat}</text>
<text x="264" y="{y+274}" fill="#d3daee" font-size="26" font-family="Fira Sans, Pretendard">{lab}</text></g>"""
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

def hangul_vol(v):
    man = round(v / 10000); eok, man = divmod(man, 10000)
    return (f"{eok}억 " if eok else "") + (f"{man:,}만 " if man else "") + "주"
def market_stats():
    """All price and volume figures come from C["history"]: [date, high|null, low|null, close, volume], oldest first."""
    H = [(_dt.date.fromisoformat(d), h, l, float(c), int(v)) for d, h, l, c, v in C["history"]]
    assert H == sorted(H, key=lambda x: x[0]), "history must be oldest first"
    last = H[-1]; day = last[0]
    m = (day.year, day.month - 1) if day.month > 1 else (day.year - 1, 12)
    for dd in range(day.day, 0, -1):
        try: mon = _dt.date(m[0], m[1], dd); break
        except ValueError: pass
    try: yr = day.replace(year=day.year - 1)
    except ValueError: yr = day.replace(year=day.year - 1, day=28)
    def span(name, start):
        base = [x for x in H if x[0] <= start][-1]; rows = [x for x in H if x[0] > base[0]]
        return dict(name=name, base=base[3], basis=f"{base[0].month}월 {base[0].day}일 종가 대비", rows=rows)
    P = [span("1주", day - _dt.timedelta(7)), span("1개월", mon)]
    if H[0][0] <= yr: P.append(span("1년", yr))
    else: P.append(dict(name="상장 이후", base=float(C.get("ipo_price", 83)), basis=f"공모가 ${C.get('ipo_price', 83)} 대비", rows=H))
    for p in P:
        p["chg"] = (last[3] / p["base"] - 1) * 100; R = p.pop("rows"); p["days"] = len(R)
        p["high"] = max(x[1] or x[3] for x in R); p["low"] = min(x[2] or x[3] for x in R); p["vol"] = sum(x[4] for x in R) / len(R)
    return dict(H=H, day=day, close=last[3], chg=(last[3] / H[-2][3] - 1) * 100, vol=last[4], vol_vs=(last[4] / P[1]["vol"] - 1) * 100, P=P)
MK = market_stats()
UP = MK["chg"] >= 0
def pct(x, n=2): return f"{x:+.{n}f}%"

def chart(rows, title, note, every):
    """Close line on top, volume bars below."""
    vals = [r[3] for r in rows]; vols = [r[4] for r in rows]; lo, hi = min(vals), max(vals); pad = (hi - lo) * .14 or 1; lo -= pad; hi += pad
    col = "#6fe3d2" if vals[-1] >= vals[0] else "#ff5c5c"; x0, x1, y0, y1, v0, v1 = 78, 682, 118, 420, 478, 596
    n = len(rows); step = (x1 - x0) / n; X = [x0 + step * (i + .5) for i in range(n)]; Y = [y1 - (v - lo) / (hi - lo) * (y1 - y0) for v in vals]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(X, Y)); area = f"{X[0]:.1f},{y1} {line} {X[-1]:.1f},{y1}"
    F = 'font-family="Fira Sans, Pretendard"'; g = ""
    for k in range(4):
        t = lo + (hi - lo) * k / 3; y = y1 - (y1 - y0) * k / 3
        g += f'<line x1="{x0}" y1="{y:.0f}" x2="{x1}" y2="{y:.0f}" stroke="rgba(255,255,255,.12)" stroke-width="2"/><text x="{x0-12}" y="{y+8:.0f}" fill="#9aa6c8" font-size="23" text-anchor="end" {F}>{t:.0f}</text>'
    lab = "".join(f'<text x="{X[i]:.0f}" y="{v1+34}" fill="#9aa6c8" font-size="23" text-anchor="middle" {F}>{rows[i][0].month}/{rows[i][0].day}</text>' for i in range(n - 1, -1, -every) if X[i] > x0 + 14)
    mv = max(vols); bars = "".join(f'<rect x="{x-step*.36:.1f}" y="{v1-(v1-v0)*v/mv:.1f}" width="{step*.72:.1f}" height="{(v1-v0)*v/mv:.1f}" rx="2" fill="{"#ff6b3d" if i == n-1 else "#7f8fd6"}"/>' for i, (x, v) in enumerate(zip(X, vols)))
    lx, ly = X[-1], Y[-1]; ty = ly - 72 if ly - 72 > y0 - 20 else ly + 24
    return f"""<svg viewBox="0 0 720 720">{GLOW}<rect x="0" y="30" width="720" height="660" rx="28" fill="rgba(7,10,22,.55)" stroke="rgba(255,255,255,.14)" stroke-width="2"/>
<text x="36" y="82" fill="#f2f4fb" font-size="30" font-family="Archivo Black, Black Han Sans">{E(title)}</text>{g}{lab}
<text x="36" y="462" fill="#b9c3e0" font-size="25" font-family="Black Han Sans">거래량</text><g class="a-fade0">{bars}</g>
<polygon class="a-fade" points="{area}" fill="{col}" fill-opacity=".18"/><polyline class="a-draw" pathLength="1" points="{line}" fill="none" stroke="{col}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round" filter="url(#g)"/>
<g class="a-fade"><circle class="a-pulse" cx="{lx:.0f}" cy="{ly:.0f}" r="13" fill="#ff6b3d" filter="url(#g)"/><rect x="{x1-150}" y="{ty:.0f}" width="150" height="48" rx="10" fill="#ff6b3d"/><text x="{x1-75}" y="{ty+35:.0f}" fill="#070a16" font-size="29" text-anchor="middle" font-family="Archivo Black">{vals[-1]:.2f}</text></g>
<text x="36" y="666" fill="#9aa6c8" font-size="23" {F}>{E(note)}</text></svg>"""

def art_ring(S):
    r = S.get("ring", {}); val = str(r.get("value", "")); pct = 0.8
    try: pct = max(0.02, min(1.0, float(val.strip("%+ ")) / 100.0))
    except Exception: pass
    full = 1570.8; fill = full * pct
    return f"""<svg viewBox="0 0 720 720">{GLOW}<style>@keyframes rf{{from{{stroke-dasharray:0 {full}}}to{{stroke-dasharray:{fill:.1f} {full}}}}}.rr{{animation:rf 1.8s ease-out .3s both}}</style><circle cx="360" cy="360" r="250" fill="none" stroke="rgba(255,255,255,.10)" stroke-width="64"/>
<circle cx="360" cy="360" r="250" fill="none" stroke="url(#og)" stroke-width="64" stroke-linecap="round" class="rr" stroke-dasharray="{fill:.1f} {full}" transform="rotate(-90 360 360)" filter="url(#g)"/>
<text class="a-fade" x="360" y="395" text-anchor="middle" fill="#f2f4fb" font-size="{190 if len(val) <= 3 else 130}" font-family="Archivo Black, Black Han Sans">{E(val)}</text><text x="360" y="455" text-anchor="middle" fill="#9aa6c8" font-size="30" font-family="Fira Sans, Pretendard" letter-spacing="4">{E(r.get("label","")).upper()}</text></svg>"""

def art_people(S):
    cols = ["#ff6b3d", "#6fe3d2"]; out = f'<svg viewBox="0 0 720 720">{GLOW}'
    for i, p in enumerate(S.get("people", [])[:2]):
        out += pcard(20 + 360 * i, E(p.get("initials","")), E(p.get("name","")).upper(), E(p.get("title","")).upper(), E(p.get("stat","")), E(p.get("label","")), cols[i], f"a-pop{i+1}")
    return out + "</svg>"

def art_servers(S):
    lab = E(S.get("art_label", "")).upper()
    plate = f'<g class="a-fade"><rect x="110" y="652" width="500" height="60" rx="14" fill="#ff6b3d"/><text x="360" y="696" text-anchor="middle" fill="#070a16" font-size="40" font-family="Anton, Black Han Sans" letter-spacing="4">{lab}</text></g>' if lab else ""
    return SERVERS_BASE + plate + "</svg>"

ARTS = {"people": art_people, "ring": art_ring, "servers": art_servers,
        "lab": lambda S: ART_LAB, "dna": lambda S: ART_SCI, "network": lambda S: ART_NET}

ED = C.get("edition", "DAILY").upper()
def page(fg, art="", src="", idx=""):
    foot_l = f'<span class="src"><b>출처</b>{E(src)}</span>' if src else f'<span>독립 제작 브리핑 · 앤트로픽과 관련 없는 채널입니다</span>'
    return f"""<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="bg"></div><div class="grid"></div><div class="slash"></div>
<div class="mast">{LOGO}<div class="word">{SHOW} <span>앤트로픽(ANT)</span> 뉴스</div><div class="dbox"><div class="dw">{E(C["weekday"]).upper()}</div><div class="dd">{E(C["date_short"]).upper()}</div></div></div>
<div class="art">{art}</div><div class="fg">{fg}</div>
<div class="foot">{foot_l}<span>{E(C["date_foot"])}{('  ·  ' + idx) if idx else ''}</span></div></body></html>"""

def sec(n, t): return f'<div class="sec"><div class="n">{n}</div><div class="t">{E(t).upper()}</div></div>'
def chips(items):
    out = '<div class="stats">'
    for k, it in enumerate(items[:3]): out += f'<div class="chip"><div class="v {"o" if k % 2 == 0 else ""}">{E(it[0])}</div><div class="l">{E(it[1])}</div></div>'
    return out + '</div>'

def cc(x): return "#6fe3d2" if x >= 0 else "#ff5c5c"
def build_scenes():
    """Returns segments: (html, narration, chapter label or None, animated?, first/last segment of its scene)."""
    seg = []; numbered = [x for x in C["scenes"] if x["type"] in ("market", "periods", "story", "calendar")]; boards = [x for x in C["scenes"] if x["type"] == "board"]
    total_items = sum(len(b["items"]) for b in boards); item0 = 0; bn = 0
    for s in C["scenes"]:
        t = s["type"]; n = next((i + 1 for i, x in enumerate(numbered) if x is s), 0); src = s.get("source", "")
        def add(html, ch, anim=False, first=True, last=True, nar=None): seg.append(dict(html=html, nar=nar or s["narration"], ch=ch, anim=anim, first=first, last=last))
        if t == "intro":
            add(page(f'<div class="bigtitle"><small style="font-size:150px">{SHOW}</small><br><span style="font-size:170px">앤트로픽(ANT)</span><br><small style="font-size:150px">뉴스</small></div><div class="sub"><span class="dpill">{E(C["date_long"])}</span><br>{E(C.get("tagline",""))}</div>', ART_INTRO), "시작", True)
        elif t == "market":
            ch = [(hangul_vol(MK["vol"]), f"거래량 (1개월 평균 대비 {MK['vol_vs']:+.0f}%)")] + [tuple(x) for x in s.get("chips", [])[:1]]
            add(page(f'<div class="col">{sec(n,"오늘의 주가")}<div class="price">${MK["close"]:.2f}<small style="color:{cc(MK["chg"])}">{pct(MK["chg"])}</small></div>' + chips(ch) + f'<p class="body" style="font-size:36px">{E(s.get("note",""))}</p></div>',
                chart(MK["H"][-8:], "ANT · 최근 8거래일 종가 (달러)", f"기준: {MK['day'].month}월 {MK['day'].day}일 미국 정규장 마감", 1), src), "오늘의 주가와 거래량", True)
        elif t == "periods":
            rows = "".join(f'<div class="pr"><div class="p">{p["name"]}<small>{p["basis"]}</small></div><div class="c" style="color:{cc(p["chg"])}">{pct(p["chg"],1)}</div><div class="x"><i>최고</i>${p["high"]:.2f}<br><i>최저</i>${p["low"]:.2f}<br><i>평균 거래</i>{hangul_vol(p["vol"])}</div></div>' for p in MK["P"])
            H = MK["H"][-260:]; full = MK["P"][2]["name"] == "1년"
            add(page(f'<div class="col">{sec(n,"기간별 주가와 거래량")}<div class="pt">{rows}</div></div>', chart(H, "ANT · 최근 1년 (달러)" if full else "ANT · 상장 이후 (달러)", "최고·최저는 장중 가격, 평균 거래는 하루 평균", max(1, round(len(H) / 6))), src), "기간별 주가와 거래량", True)
        elif t == "board":
            bn += 1; K = s["items"]; assert 1 <= len(K) <= 4, "a board holds 1 to 4 items; use a second board for more"
            for a, it in enumerate(K):
                rows = "".join(f'<div class="bi {"on" if j == a else ("next" if j > a else "")}"><div class="no">{item0+j+1}</div><div class="k">{E(x["tag"])}</div><div class="t">{E(x["text"])}</div><div class="w">{E(x["when"])}</div></div>' for j, x in enumerate(K))
                add(page(f'<div class="h2 up">{"이번 주" if WEEKLY else "오늘의"} <span>뉴스 {total_items}가지</span></div><div class="bd">{rows}</div>', src=src, idx=f"{bn} / {len(boards)}" if len(boards) > 1 else ""),
                    ("한눈에 보는 뉴스" if bn == 1 else None) if a == 0 else None, False, a == 0, a == len(K) - 1, it["narration"])
            item0 += len(K)
        elif t == "story":
            hl = E(s["headline"]) + (f' <em>{E(s["accent"])}</em>' if s.get("accent") else "")
            art = ARTS.get(s.get("art", "network"), ARTS["network"])(s)
            add(page(f'<div class="col">{sec(n, s["label"])}<h1 style="font-size:88px">{hl}</h1><div class="wb"><b>무슨 일</b><span>{E(s["what"])}</span></div><div class="wb"><b class="o">왜 중요</b><span>{E(s["why"])}</span></div>' + chips(s.get("chips", [])[:3]) + '</div>', art, src), s.get("chapter", s["label"]), True)
        elif t == "calendar":
            rows = "".join(f'<div class="ci"><div class="d">{E(a)}</div><div class="t">{E(b)}<small>{E(c)}</small></div></div>' for a, b, c in s["items"][:5])
            add(page(f'<div class="h2 up">앞으로 <span>지켜볼 일정</span></div><div class="cal">{rows}</div>', src=src), "앞으로의 일정")
        elif t == "sources":
            items = "".join(f'<div class="sitem"><span class="k">{E(a)}</span><span>{E(b)}</span><span class="d">{E(c)}</span></div>' for a, b, c in s["items"][:8])
            add(page(f'<div class="h2">출처</div><div class="slist">{items}</div>' + ("" if len(s["items"]) > 7 else '<div class="bye">이상 브리핑이었습니다.</div>')), "출처")
        elif t == "cta":
            add(page('<div class="col"><div class="sec"><div class="t" style="color:#ff6b3d">마치기 전에</div></div><h1>구독과 <em>좋아요</em></h1><p class="body">앤트로픽 속보와 주가, 경쟁사 소식을 매일 전해드립니다. 구독과 좋아요, 알림 설정으로 브리핑을 놓치지 마세요.</p>' + chips([("월~토 아침","데일리 브리핑"),("일요일","주간 심층 브리핑")]) + '</div>', ART_CTA), "마무리", True)
        else: raise SystemExit(f"unknown scene type {t}")
    return seg

def _chunks(text, n=110):
    out = [""]
    for x in re.split(r"(?<=[.!?])\s+", text.strip()):
        if out[-1] and len(out[-1]) + len(x) > n: out.append(x)
        else: out[-1] = (out[-1] + " " + x).strip()
    return out

def _say(t, x, sid, speed):
    import numpy as np, sherpa_onnx as so
    parts = []
    for c in _chunks(x):
        g = so.GenerationConfig(); g.sid = sid; g.speed = speed; g.num_steps = 24; g.extra = {"lang": "ko"}
        o = t.generate(c, g); sr = o.sample_rate; w = np.array(o.samples, dtype=np.float32)
        k = np.where(np.abs(w) > 0.01)[0]; w = w[max(0, k[0] - int(.03*sr)): k[-1] + int(.08*sr)] if len(k) else w
        parts += [w, np.zeros(int(.24 * sr), dtype=np.float32)]
    return parts

def tts(lines):
    """Supertonic 3 (on-device). Two anchors take turns, line by line: sid 1 (F2, female) opens, sid 5 (M1, male) follows.
    ANT_VOICES="sid:speed,sid:speed" changes them."""
    import numpy as np, soundfile as sf, sherpa_onnx as so
    d = _glob.glob(os.path.join(CACHE, "sherpa-onnx-supertonic-3*", ""))[0]
    m = so.OfflineTtsSupertonicModelConfig(duration_predictor=d+"duration_predictor.int8.onnx", text_encoder=d+"text_encoder.int8.onnx", vector_estimator=d+"vector_estimator.int8.onnx",
        vocoder=d+"vocoder.int8.onnx", tts_json=d+"tts.json", unicode_indexer=d+"unicode_indexer.bin", voice_style=d+"voice.bin")
    make = lambda: so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(supertonic=m, num_threads=4)))
    eq = "highpass=f=80,equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=3200:t=q:w=1.0:g=3,acompressor=threshold=-20dB:ratio=3.5:attack=5:release=80:makeup=2,loudnorm=I=-17:TP=-2"
    anchors = [(int(v.split(":")[0]), float(v.split(":")[1])) for v in os.environ.get("ANT_VOICES", "1:1.35,5:1.4").split(",")]
    durs = []; t = None
    for i, x in enumerate(lines):
        parts = []; sid, speed = anchors[i % len(anchors)]; raw = os.path.join(WORK, f"raw{i}.wav")
        kept = os.path.join(CACHE, "tts", hashlib.md5(f"{sid}|{speed}|{x}".encode()).hexdigest() + ".wav"); os.makedirs(os.path.dirname(kept), exist_ok=True)
        if not os.path.exists(kept):
            t = t or make(); parts = _say(t, x, sid, speed); sf.write(kept + ".tmp.wav", np.concatenate(parts[:-1]), t.sample_rate); os.replace(kept + ".tmp.wav", kept)
        a, sr = sf.read(kept, dtype="float32"); sf.write(raw, a, sr)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", eq, "-ar", "44100", os.path.join(WORK, f"n{i}.wav")], check=True)
        durs.append(len(a) / sr)
    return durs

ART_IDX = set()
def _shoot(scenes, durs, only, anim):
    with sync_playwright() as p:
        b = p.chromium.launch(**BROWSER); pg = b.new_page(viewport={"width": W, "height": H})
        for i, html in enumerate(scenes):
            if i not in only: continue
            pg.set_content(html); pg.wait_for_timeout(200)
            pg.evaluate("document.body.className='hidefg'"); pg.screenshot(path=os.path.join(WORK, f"bg{i}.png"))
            pg.evaluate("document.body.className='hidebg'"); pg.screenshot(path=os.path.join(WORK, f"fg{i}.png"), omit_background=True)
            pg.evaluate("document.body.className=''"); pg.evaluate("document.getAnimations().forEach(a=>{a.pause();a.currentTime=6000})")
            pg.screenshot(path=os.path.join(OUTDIR, f"check_scene{i}.jpg"), type="jpeg", quality=80)
            if i in anim:
                d = os.path.join(WORK, f"art{i}"); os.makedirs(d, exist_ok=True)
                pg.evaluate("document.body.className='hidefg'")
                for kf in range(int(durs[i] * FPS)):
                    pg.evaluate(f"document.getAnimations().forEach(a=>{{a.currentTime={kf*1000/FPS}}})")
                    pg.screenshot(path=os.path.join(d, f"{kf:05d}.jpg"), type="jpeg", quality=95, clip={"x": 1128, "y": 190, "width": 720, "height": 720})
        b.close()

def shots_and_film(scenes, durs):
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(min(4, os.cpu_count() or 2)) as ex:
        list(ex.map(_shoot, [scenes]*len(scenes), [durs]*len(scenes), [{i} for i in range(len(scenes))], [ART_IDX]*len(scenes)))

def render(durs, seg):
    total = sum(durs); off = 0.0; parts = []; bar = os.path.join(WORK, "bar.png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"color=c=0xff6b3d:s={W}x12", "-frames:v", "1", bar], check=True)
    for i, d in enumerate(durs):
        tmp = os.path.join(WORK, f"tmp_s{i}.mp4"); fin = os.path.join(WORK, f"s{i}.mp4")
        extra = ["-framerate", str(FPS), "-i", os.path.join(WORK, f"art{i}", "%05d.jpg")] if i in ART_IDX else []
        base = "[b0][3:v]overlay=x=1128:y=190[b];" if i in ART_IDX else "[b0]null[b];"
        fc = (f"[0:v]loop=-1:1,trim=duration={d},setpts=PTS-STARTPTS,fps={FPS}[b0];" + base +
              f"[1:v]format=rgba,loop=-1:1,trim=duration={d},setpts=PTS-STARTPTS,{"fade=in:st=0.2:d=0.5:alpha=1" if seg[i]["first"] else "null"}[f];"
              f"[2:v]loop=-1:1,trim=duration={d},setpts=PTS-STARTPTS[p];[b][f]overlay=x=0:y=0[v1];"
              f"[v1][p]overlay=x='-W+W*({off}+t)/{total}':y=H-12,{'fade=in:st=0:d=0.25,' if seg[i]['first'] else ''}{f'fade=out:st={d-0.25}:d=0.25,' if seg[i]['last'] else ''}format=yuv420p[v]")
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
        fl.append(f"[{i}:a]aresample=44100,adelay={500 if seg[i]["first"] else 150}:all=1,apad,atrim=duration={d},asetpts=PTS-STARTPTS[a{i}]")
    fl.append("".join(f"[a{i}]" for i in range(len(durs))) + f"concat=n={len(durs)}:v=0:a=1,loudnorm=I=-16:TP=-1.5[a]")
    nar = os.path.join(WORK, "narration.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", ";".join(fl), "-map", "[a]", "-ac", "2", nar], check=True)
    tmp = os.path.join(WORK, "tmp_out.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", joined, "-i", nar, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, os.path.join(OUTDIR, "video.mp4"))

def thumbnail():
    vals = [x[3] for x in MK["H"][-8:]]; lo, hi = min(vals), max(vals); pad = (hi - lo) * 0.15 or 1; lo -= pad; hi += pad
    col = "#16c784" if UP else "#ea3943"; arrow = "▲" if UP else "▼"
    x0, x1, y0, y1 = 40, 600, 40, 300; n = max(1, len(vals) - 1)
    pts = [(x0 + (x1 - x0) * i / n, y1 - (v - lo) / (hi - lo) * (y1 - y0)) for i, v in enumerate(vals)]
    line = " ".join(f"{x:.0f},{y:.0f}" for x, y in pts); area = f"{x0},{y1+40} {line} {x1},{y1+40}"
    hook = E(C.get("thumb_hook", "")).upper(); hs = 82 if len(hook) <= 26 else (66 if len(hook) <= 34 else 54)
    html = f"""<html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1280px;height:720px;overflow:hidden;font-family:'Fira Sans','Pretendard',sans-serif;color:#f2f4fb;background:radial-gradient(900px 600px at 85% 20%,#2a3f95 0%,rgba(42,63,149,0) 62%),radial-gradient(700px 520px at 0% 100%,#7a2b33 0%,rgba(122,43,51,0) 60%),linear-gradient(135deg,#060914,#0c1330 55%,#060914)}}
.mast{{position:absolute;left:0;right:0;top:0;height:104px;background:rgba(4,6,14,.92);border-bottom:6px solid #ff6b3d;display:flex;align-items:center;padding:0 44px;gap:20px}}
.word{{font-family:'Anton','Black Han Sans';font-size:62px;letter-spacing:.04em}} .word span{{color:#ff6b3d}}
.date{{position:absolute;left:44px;top:146px;background:#f2f4fb;color:#060914;border-radius:22px;padding:6px 34px 14px;box-shadow:0 18px 50px rgba(0,0,0,.55);transform:rotate(-2deg)}}
.date .d{{font-family:'Anton','Black Han Sans';font-size:196px;line-height:1.04;letter-spacing:.01em;white-space:nowrap}}
.date .y{{font-family:'Archivo Black','Black Han Sans';font-size:46px;letter-spacing:.12em;display:flex;justify-content:space-between;gap:40px;margin-top:-6px}}
.date .y b{{color:#ff6b3d}}
.right{{position:absolute;left:740px;top:136px;width:500px}}
.tick{{font-family:'Archivo Black','Black Han Sans';font-size:40px;letter-spacing:.08em;color:#6fe3d2}}
.price{{font-family:'Archivo Black','Black Han Sans';font-size:100px;line-height:1.05;letter-spacing:-.02em;text-shadow:0 8px 30px rgba(0,0,0,.6)}}
.chg{{display:inline-block;font-family:'Archivo Black','Black Han Sans';font-size:50px;background:{col};color:#04140c;border-radius:14px;padding:2px 22px;margin-top:8px}}
.hook{{position:absolute;left:44px;right:44px;bottom:38px;background:#ff6b3d;color:#060914;border-radius:18px;padding:10px 30px;font-family:'Anton','Black Han Sans';font-size:{hs}px;letter-spacing:.02em;white-space:nowrap;text-align:center;overflow:hidden}}
svg.ch{{position:absolute;left:700px;top:330px;width:560px;height:300px;opacity:.95}}
</style></head><body>
<svg class="ch" viewBox="0 0 640 340"><polygon points="{area}" fill="{col}" opacity=".22"/><polyline points="{line}" fill="none" stroke="{col}" stroke-width="12" stroke-linejoin="round" stroke-linecap="round"/><circle cx="{pts[-1][0]:.0f}" cy="{pts[-1][1]:.0f}" r="20" fill="#f2f4fb" stroke="{col}" stroke-width="10"/></svg>
<div class="mast"><svg width="68" height="68" viewBox="0 0 100 100"><rect x="4" y="4" width="92" height="92" rx="20" fill="#ff6b3d"/><rect x="22" y="52" width="13" height="26" rx="3" fill="#070a16"/><rect x="43.5" y="38" width="13" height="40" rx="3" fill="#070a16"/><rect x="65" y="22" width="13" height="56" rx="3" fill="#070a16"/><circle cx="28.5" cy="30" r="8" fill="#070a16"/></svg><div class="word">{SHOW} <span>앤트로픽(ANT)</span> 뉴스</div></div>
<div class="date"><div class="d">{E(C["thumb_date"]).upper()}</div><div class="y"><span>{E(C["weekday"]).upper()}</span><b>{E(C["year"])}</b></div></div>
<div class="right"><div class="tick">ANT · NASDAQ</div><div class="price">${MK["close"]:.2f}</div><div class="chg">{arrow} {abs(MK["chg"]):.2f}%</div></div>
<div class="hook">{hook}</div></body></html>"""
    with sync_playwright() as p:
        b = p.chromium.launch(**BROWSER); pg = b.new_page(viewport={"width": 1280, "height": 720}); pg.set_content(html); pg.wait_for_timeout(300)
        pg.screenshot(path=os.path.join(OUTDIR, "thumb.png")); b.close()

if __name__ == "__main__":
    if STATS:
        print(f'{MK["day"]} close {MK["close"]:.2f} change {pct(MK["chg"])} volume {hangul_vol(MK["vol"])} vs 1-month average {MK["vol_vs"]:+.0f}%')
        for p in MK["P"]: print(f'{p["name"]} ({p["basis"]} {p["base"]:.2f}, {p["days"]} sessions): {pct(p["chg"],1)} high {p["high"]:.2f} low {p["low"]:.2f} average volume {hangul_vol(p["vol"])}')
        print("last closes", [(str(x[0]), x[3]) for x in MK["H"][-8:]]); sys.exit()
    seg = build_scenes()
    bad = [x["nar"] for x in seg if re.search(r"[0-9A-Za-z$%]", x["nar"])]
    assert not bad, f"narration must be Hangul only: {bad}"
    ART_IDX.update(i for i, x in enumerate(seg) if x["anim"])
    adur = tts([x["nar"] for x in seg])
    print("speech", round(sum(adur), 1), [round(x, 1) for x in adur], flush=True)
    durs = [round((a + (1.3 if x["first"] and x["last"] else .85 if x["first"] or x["last"] else .5)) * FPS) / FPS for a, x in zip(adur, seg)]
    shots_and_film([x["html"] for x in seg], durs); render(durs, seg); thumbnail()
    marks = []; t = 0.0
    for d, x in zip(durs, seg):
        if x["ch"]: marks.append(f"{int(t)//60:02d}:{int(t)%60:02d} {x['ch']}")
        t += d
    json.dump({"duration": round(sum(durs), 1), "chapters": marks}, open(os.path.join(OUTDIR, "info.json"), "w"), ensure_ascii=False, indent=1)
    print("OK", os.path.join(OUTDIR, "video.mp4"), round(sum(durs), 1), marks)
