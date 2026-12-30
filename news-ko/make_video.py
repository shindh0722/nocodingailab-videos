"""오늘의 앤트로픽(ANT) 뉴스 video builder, scene list edition (Korean, DAILY or WEEKLY).
Usage: python make_video.py content.json outdir   |   python make_video.py --stats content.json   (see README.md)"""
import calendar, hashlib, math, subprocess, os, re, sys, json, html as _html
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
def E(s): return _html.escape(str(s), quote=False)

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

# Finance desk look: navy surfaces, white type, one orange accent. Korean market colours: red is up, blue is down.
UPC, DNC, ACC, TX, MU, LN = "#f04452", "#4a90ff", "#ff6b3d", "#eef2f9", "#93a1bd", "#26344f"
CSS = """
*{box-sizing:border-box;margin:0;padding:0;word-break:keep-all}
html,body{width:1920px;height:1080px;background:transparent;font-family:'Pretendard',sans-serif;color:#eef2f9;overflow:hidden;font-variant-numeric:tabular-nums}
.bg{position:absolute;inset:0;background:linear-gradient(180deg,#0b1325 0%,#0a1020 100%)}
.mast{position:absolute;left:0;right:0;top:0;height:104px;background:#070c18;border-bottom:2px solid #26344f;display:flex;align-items:center;padding:0 72px;gap:20px}
.logo{width:52px;height:52px}
.word{font-size:40px;font-weight:800;letter-spacing:-.01em}
.tk{margin-left:auto;font-size:32px;font-weight:600;color:#c9d3e6;display:flex;gap:18px;align-items:baseline}.tk b{font-weight:800;color:#eef2f9}
.md{font-size:32px;font-weight:600;color:#c9d3e6;border-left:2px solid #26344f;padding-left:28px;margin-left:12px}
.foot{position:absolute;left:72px;right:72px;bottom:34px;display:flex;justify-content:space-between;font-size:25px;color:#93a1bd}
.art{position:absolute}
.fg{position:absolute;inset:0}
.hd{position:absolute;left:72px;right:72px;top:142px}
.hd .l{font-size:32px;font-weight:700;color:#ff6b3d}
.hd .t{font-size:70px;font-weight:800;letter-spacing:-.02em;line-height:1.18;margin-top:4px}
.hd .t small{font-size:34px;font-weight:500;color:#93a1bd;letter-spacing:0;margin-left:20px}
table{border-collapse:collapse;width:100%}
td,th{text-align:left;font-weight:500}
.kf{position:absolute;left:72px;top:330px;width:700px}
.kf .px{font-size:132px;font-weight:800;letter-spacing:-.03em;line-height:1}
.kf .ch{font-size:50px;font-weight:700;margin:12px 0 26px}
.kf td{font-size:36px;padding:15px 0;border-top:2px solid #26344f;color:#93a1bd}.kf td+td{text-align:right;color:#eef2f9;font-weight:700}
.pt{position:absolute;left:72px;top:318px;width:900px}
.pt th{font-size:27px;color:#93a1bd;padding:0 0 14px;text-align:right}.pt th:first-child{text-align:left}
.pt td{font-size:40px;font-weight:700;border-top:2px solid #26344f;padding:30px 0;text-align:right}.pt td:first-child{text-align:left}.pt td small{display:block;font-size:25px;font-weight:500;color:#93a1bd;margin-top:6px}
.nt{position:absolute;left:72px;font-size:34px;line-height:1.5;color:#c9d3e6}
.bd{position:absolute;left:72px;right:72px;top:318px}
.bd .r{display:grid;grid-template-columns:70px 170px 1fr 230px;gap:24px;align-items:center;height:146px;border-top:2px solid #26344f;padding:0 30px;border-left:8px solid transparent}
.bd .r:last-child{border-bottom:2px solid #26344f}
.bd .no{font-size:42px;font-weight:700;color:#93a1bd}.bd .k{font-size:34px;font-weight:700;color:#93a1bd}.bd .x{font-size:50px;font-weight:700;letter-spacing:-.015em;line-height:1.2;color:#c9d3e6}.bd .w{font-size:31px;color:#93a1bd;text-align:right}
.bd .on{background:#17233d;border-left-color:#ff6b3d}.bd .on .x,.bd .on .no{color:#fff}.bd .on .k,.bd .on .w{color:#ffb79e}
.bd .next .x{color:#7d8aa5}
.st{position:absolute;left:72px;top:336px;width:1130px}
.st .r{display:grid;grid-template-columns:190px 1fr;gap:26px;border-top:2px solid #26344f;padding:28px 0}
.st .r b{font-size:34px;font-weight:700;color:#ff8a63;line-height:1.5}.st .r span{font-size:39px;line-height:1.42;font-weight:500}
.sd{position:absolute;right:72px;top:336px;width:560px;background:#111b30;border:2px solid #26344f;padding:26px 36px 14px}
.sd h4{font-size:30px;font-weight:700;color:#93a1bd;margin-bottom:12px}
.sd div{border-top:2px solid #26344f;padding:20px 0}.sd b{display:block;font-size:56px;font-weight:800;letter-spacing:-.02em;line-height:1.15}.sd span{font-size:29px;color:#93a1bd}
.cal{position:absolute;left:72px;right:72px;top:300px}
.cal td{font-size:39px;font-weight:700;border-top:2px solid #26344f;height:81px;white-space:nowrap}.cal td:first-child{width:290px;color:#ff8a63}.cal td:nth-child(3){font-size:32px;font-weight:500;color:#c9d3e6}.cal td:last-child{width:130px;text-align:right;font-size:34px;color:#eef2f9}.cal i{display:inline-block;width:20px;height:20px;margin-right:18px}
.lg{position:absolute;right:72px;top:206px;display:flex;gap:30px;font-size:29px;font-weight:600;color:#c9d3e6}.lg i{display:inline-block;width:22px;height:22px;margin-right:10px;vertical-align:-2px}
.mos{position:absolute;left:72px;right:72px;top:276px;display:grid;grid-template-columns:1fr 1fr;gap:44px}
.mo h3{font-size:38px;font-weight:800;margin-bottom:8px}.mo table{table-layout:fixed}.mo th{font-size:26px;color:#93a1bd;text-align:left;padding:0 0 6px 10px}
.mo td{height:98px;border:2px solid #22304a;vertical-align:top;padding:3px 5px;font-size:27px;font-weight:600;line-height:1.05}.mo .we{color:#6f7d99}.mo .o{border-color:#141d31}.mo .ev{background:#17233d;color:#fff}.mo .td{outline:3px solid #eef2f9;outline-offset:-3px}
.mo b{display:block;font-size:27px;font-weight:700;line-height:30px;margin-top:2px;text-align:center;letter-spacing:-.04em;white-space:nowrap}
.src{position:absolute;left:72px;right:72px;top:300px}
.src td{font-size:33px;border-top:2px solid #26344f;height:72px;color:#c9d3e6}.src td:first-child{width:300px;font-weight:700;color:#eef2f9}.src td:last-child{text-align:right;color:#93a1bd;font-size:29px}
.it{position:absolute;left:72px;top:168px;width:820px}
.it .a{font-size:108px;font-weight:900;letter-spacing:-.035em;line-height:1.14}
.it .d{font-size:44px;font-weight:600;color:#c9d3e6;margin-top:26px}
.it ol{list-style:none;margin-top:36px}.it li{font-size:36px;font-weight:600;border-top:2px solid #26344f;padding:15px 0;color:#c9d3e6}.it li i{font-style:normal;color:#ff8a63;display:inline-block;width:70px;font-weight:700}
.ct{position:absolute;left:72px;top:250px;width:1776px}
.ct .a{font-size:92px;font-weight:900;letter-spacing:-.03em;line-height:1.2}.ct p{font-size:42px;color:#c9d3e6;margin:22px 0 56px;line-height:1.5}
.ct td{font-size:44px;font-weight:700;border-top:2px solid #26344f;height:112px}.ct td:first-child{width:420px;color:#ff8a63}.ct td:last-child{font-weight:500;color:#c9d3e6;font-size:38px}
@keyframes wipe{from{width:0}to{width:100%}}@keyframes fi{from{opacity:0}to{opacity:1}}
.a-w{animation:wipe 1.7s cubic-bezier(.3,0,.2,1) .25s both}.a-f{animation:fi .5s ease-out 1.8s both}
.hidefg .fg{display:none}
.hidebg .bg,.hidebg .mast,.hidebg .foot,.hidebg .art{display:none}
"""
LOGO = '<svg class="logo" viewBox="0 0 100 100"><rect x="2" y="2" width="96" height="96" rx="14" fill="#ff6b3d"/><rect x="22" y="52" width="13" height="26" fill="#070c18"/><rect x="43.5" y="38" width="13" height="40" fill="#070c18"/><rect x="65" y="22" width="13" height="56" fill="#070c18"/></svg>'
def cc(x): return UPC if x >= 0 else DNC
def arrow(x): return "▲" if x >= 0 else "▼"
def move(x, n=2): return f'<span style="color:{cc(x)}">{arrow(x)} {abs(x):.{n}f}%</span>'
NAME = "주간 앤트로픽(ANT) 뉴스" if WEEKLY else "오늘의 앤트로픽(ANT) 뉴스"

def nice(lo, hi, n=5):
    raw = (hi - lo) / n; m = 10 ** math.floor(math.log10(raw)); st = next(k * m for k in (1, 2, 2.5, 5, 10) if k * m >= raw)
    a = math.floor(lo / st) * st; out = [a]
    while out[-1] < hi: out.append(out[-1] + st)
    return out

def chart(rows, title, w, h, every, base=None, marks=True):
    """Price line with a price axis on the right, dated ticks, and volume columns with their own axis."""
    vals = [r[3] for r in rows]; vols = [r[4] for r in rows]; n = len(rows); up = vals[-1] >= (base or vals[0]); col = cc(1 if up else -1)
    T = nice(min(vals + ([base] if base else [])), max(vals)); lo, hi = T[0], T[-1]
    x0, x1 = 28, w - 112; y0 = 92; y1 = int(h * .66); v0 = y1 + 64; v1 = h - 58; step = (x1 - x0) / n
    X = [x0 + step * (i + .5) for i in range(n)]; Yf = lambda v: y1 - (v - lo) / (hi - lo) * (y1 - y0); F = "font-family='Pretendard' font-weight='500'"
    g = "".join(f'<line x1="{x0}" x2="{x1}" y1="{Yf(t):.1f}" y2="{Yf(t):.1f}" stroke="#22304a" stroke-width="2"/><text x="{x1+14}" y="{Yf(t)+9:.1f}" fill="{MU}" font-size="25" {F}>{t:g}</text>' for t in T)
    mv = max(vols); VT = [t for t in nice(0, mv, 3)[1:] if t <= mv * 1.02] or [mv]; vm = mv * 1.05; Vf = lambda v: v1 - (v1 - v0) * v / vm
    g += f'<line x1="{x0}" x2="{x1}" y1="{v1}" y2="{v1}" stroke="#3a4b6d" stroke-width="2"/>' + "".join(f'<line x1="{x0}" x2="{x1}" y1="{Vf(t):.1f}" y2="{Vf(t):.1f}" stroke="#22304a" stroke-width="2"/><text x="{x1+14}" y="{Vf(t)+9:.1f}" fill="{MU}" font-size="24" {F}>{t/1e8:g}억</text>' for t in VT)
    ix = [i for i in range(n - 1, -1, -every)]
    g += "".join(f'<line x1="{X[i]:.1f}" x2="{X[i]:.1f}" y1="{y0}" y2="{v1}" stroke="#18233a" stroke-width="2"/><text x="{X[i]:.1f}" y="{v1+36}" fill="{MU}" font-size="25" text-anchor="middle" {F}>{rows[i][0].month}/{rows[i][0].day}</text>' for i in ix if X[i] > x0 + 20)
    bars = "".join(f'<rect x="{X[i]-step*.34:.1f}" y="{Vf(v):.1f}" width="{step*.68:.1f}" height="{v1-Vf(v):.1f}" fill="{cc(vals[i]-vals[i-1]) if i else "#5c6b88"}" fill-opacity=".8"/>' for i, v in enumerate(vols))
    pl = " ".join(f"{x:.1f},{Yf(v):.1f}" for x, v in zip(X, vals)); ly = Yf(vals[-1]); extra = ""
    if base: extra += f'<line x1="{x0}" x2="{x1}" y1="{Yf(base):.1f}" y2="{Yf(base):.1f}" stroke="#c9d3e6" stroke-width="2" stroke-dasharray="10 8"/><text x="{x1-8}" y="{Yf(base)-12:.1f}" fill="#c9d3e6" font-size="25" text-anchor="end" {F}>공모가 ${base:g}</text>'
    if marks:
        k = max(range(n), key=lambda i: vals[i])
        if k != n - 1: extra += f'<circle cx="{X[k]:.1f}" cy="{Yf(vals[k]):.1f}" r="7" fill="#eef2f9"/><text x="{min(max(X[k], x0+130), x1-130):.1f}" y="{Yf(vals[k])-20:.1f}" fill="#eef2f9" font-size="25" text-anchor="middle" {F}>최고 종가 {vals[k]:.2f}</text>'
    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="font-variant-numeric:tabular-nums"><rect x="1" y="1" width="{w-2}" height="{h-2}" fill="#0e172b" stroke="{LN}" stroke-width="2"/>
<text x="{x0}" y="50" fill="{TX}" font-size="30" font-family="Pretendard" font-weight="700">{E(title)}</text><text x="{w-24}" y="50" fill="{MU}" font-size="25" text-anchor="end" {F}>단위: 달러</text>{g}
<text x="{x0}" y="{y1+44}" fill="{MU}" font-size="25" {F}>거래량 (주)</text>
<svg class="a-w" x="0" y="0" width="100%" height="{h}" preserveAspectRatio="xMinYMin slice">{bars}<polygon points="{X[0]:.1f},{y1} {pl} {X[-1]:.1f},{y1}" fill="{col}" fill-opacity=".10"/><polyline points="{pl}" fill="none" stroke="{col}" stroke-width="5" stroke-linejoin="round"/></svg>
<g class="a-f">{extra}<circle cx="{X[-1]:.1f}" cy="{ly:.1f}" r="8" fill="{col}"/><rect x="{x1+4}" y="{ly-23:.1f}" width="102" height="46" fill="{col}"/><text x="{x1+55}" y="{ly+10:.1f}" fill="#fff" font-size="28" font-weight="700" text-anchor="middle" font-family="Pretendard">{vals[-1]:.2f}</text></g></svg>"""

def page(fg, art="", box=None, src="", idx=""):
    x, y, w, h = box or (0, 0, 0, 0)
    foot = f"자료: {E(src)}" if src else "독립 제작 브리핑 · 앤트로픽과 관련 없는 채널 · 투자 조언 아님"
    return f"""<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="bg"></div>
<div class="mast">{LOGO}<div class="word">{NAME}</div><div class="tk">ANT <b>{MK["close"]:.2f}</b> {move(MK["chg"])}</div><div class="md">{E(C["date_short"])} {E(C["weekday"])}</div></div>
<div class="art" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">{art}</div><div class="fg">{fg}</div><div class="foot"><span>{foot}</span><span>{E(idx)}</span></div></body></html>"""
def hd(label, title, small=""): return f'<div class="hd"><div class="l">{E(label)}</div><div class="t">{E(title)}{f"<small>{E(small)}</small>" if small else ""}</div></div>'

TODAY = _dt.date(*map(int, re.findall(r"\d+", C["date_foot"])[:3])) if "date_foot" in C else MK["day"]
KINDS = {"lockup": ("보호예수 해제", "#ff6b3d"), "policy": ("청문회·규제", "#a78bfa"), "earn": ("실적", "#34c38f"), "index": ("지수", "#4a90ff"), "industry": ("업계 행사", "#e0b341"), "deriv": ("옵션 만기", "#6b7fa8"), "holiday": ("미국 휴장", "#3a4763")}
def month(EV, y, m):
    out = "".join(f"<th>{w}</th>" for w in "일월화수목금토")
    body = ""
    for w in calendar.Calendar(firstweekday=6).monthdatescalendar(y, m):
        body += "<tr>"
        for d in w:
            K = [e for e in EV if e["d"] == d and d.month == m][:2]
            tags = "".join(f'<b style="background:{KINDS[e["kind"]][1]};color:{"#dfe6f3" if e["kind"] in ("holiday","deriv") else "#0a0f1c"}">{E(e["short"])}</b>' for e in K)
            body += f'<td class="{"o" if d.month != m else ""} {"we" if d.weekday() > 4 else ""} {"ev" if any(e["kind"] not in ("holiday","deriv") for e in K) else ""} {"td" if d == TODAY and d.month == m else ""}">{d.day if d.month == m else ""}{tags}</td>'
        body += "</tr>"
    return f'<div class="mo"><h3>{y}년 {m}월</h3><table><tr>{out}</tr>{body}</table></div>'

def build_scenes():
    """Returns segments: html, narration, chapter label or None, box of the animated chart or None, first/last segment of its scene."""
    seg = []; boards = [x for x in C["scenes"] if x["type"] == "board"]; total = sum(len(b["items"]) for b in boards); item0 = bn = 0
    d = MK["day"]; asof = f"{d.month}월 {d.day}일 미국 정규장 마감"; last = MK["H"][-1]; L = MK["H"][-260:]; since = MK["P"][2]["name"] != "1년"; stories = [x for x in C["scenes"] if x["type"] == "story"]
    long_title = "ANT 종가, 상장 이후" if since else "ANT 종가, 최근 1년"
    for s in C["scenes"]:
        t = s["type"]; src = s.get("source", "")
        def add(html, ch, box=None, first=True, last=True, nar=None): seg.append(dict(html=html, nar=nar or s["narration"], ch=ch, box=box, first=first, last=last))
        if t == "intro":
            ag = s.get("agenda") or ["주가와 거래량", f"주요 뉴스 {total}건", "심층 분석", "향후 일정"]; box = (960, 170, 888, 800)
            add(page(f'<div class="it"><div class="a">{"주간" if WEEKLY else "오늘의"}<br>앤트로픽(ANT)<br>뉴스</div><div class="d">{E(C["date_long"])}</div><ol>' + "".join(f"<li><i>{i+1}</i>{E(a)}</li>" for i, a in enumerate(ag[:4])) + '</ol></div>',
                chart(L, long_title, box[2], box[3], max(1, round(len(L) / 6)), marks=False), box), "시작", box)
        elif t == "market":
            box = (840, 318, 1008, 670); hl = (f"${last[1]:.2f}" if last[1] else "미확인") + " / " + (f"${last[2]:.2f}" if last[2] else "미확인"); df = MK["close"] - MK["H"][-2][3]
            rows = [("거래량", hangul_vol(MK["vol"])), ("1개월 평균 대비", f'{MK["vol_vs"]:+.0f}%')] + ([("장중 고가 / 저가", hl)] if last[1] and last[2] else []) + [(b, a) for a, b in s.get("chips", [])[:2]]
            add(page(hd("오늘의 주가", "ANT 마감 시황", asof) + f'<div class="kf"><div class="px">${MK["close"]:.2f}</div><div class="ch" style="color:{cc(df)}">{arrow(df)} {abs(df):.2f} ({MK["chg"]:+.2f}%)</div><table>' + "".join(f"<tr><td>{E(a)}</td><td>{E(b)}</td></tr>" for a, b in rows[:4]) + f'</table><p style="font-size:33px;line-height:1.5;color:#c9d3e6;border-top:2px solid {LN};padding-top:18px">{E(s.get("note",""))}</p></div>',
                chart(MK["H"][-8:], "최근 8거래일 종가와 거래량", box[2], box[3], 1), box, src), "주가와 거래량", box)
        elif t == "periods":
            box = (1010, 318, 838, 670)
            rows = "".join(f'<tr><td>{p["name"]}<small>{p["basis"]}</small></td><td>{move(p["chg"],1)}</td><td>{p["high"]:.2f}<small>최저 {p["low"]:.2f}</small></td><td>{hangul_vol(p["vol"])[:-2]}</td></tr>' for p in MK["P"])
            add(page(hd("기간별 추이", "주가와 거래량 비교") + f'<div class="pt"><table><tr><th>기간</th><th>등락률</th><th>장중 최고·최저</th><th>일평균 거래량</th></tr>{rows}</table></div>' + (f'<p class="nt" style="top:850px;width:890px">{E(s["note"])}</p>' if s.get("note") else ""),
                chart(L, long_title, box[2], box[3], max(1, round(len(L) / 6)), base=float(C.get("ipo_price", 83)) if since else None), box, src), "기간별 추이", box)
        elif t == "board":
            bn += 1; K = s["items"]; assert 1 <= len(K) <= 4, "a board holds 1 to 4 items; use a second board for more"
            for a, it in enumerate(K):
                rows = "".join(f'<div class="r {"on" if j == a else ("next" if j > a else "")}"><div class="no">{item0+j+1}</div><div class="k">{E(x["tag"])}</div><div class="x">{E(x["text"])}</div><div class="w">{E(x["when"])}</div></div>' for j, x in enumerate(K))
                add(page(hd("헤드라인", ("이번 주" if WEEKLY else "오늘의") + f" 주요 뉴스 {total}건") + f'<div class="bd">{rows}</div>', src=src, idx=f"{bn} / {len(boards)}" if len(boards) > 1 else ""),
                    "주요 뉴스" if a == 0 and bn == 1 else None, None, a == 0, a == len(K) - 1, it["narration"])
            item0 += len(K)
        elif t == "story":
            rows = [("핵심 내용", s["what"]), ("의미", s["why"])] + ([("남은 변수", s["open"])] if s.get("open") else [])
            side = "".join(f"<div><b>{E(a)}</b><span>{E(b)}</span></div>" for a, b in s.get("chips", [])[:3])
            add(page(hd(f'심층 {stories.index(s)+1} · {s["label"]}', (s["headline"] + " " + s.get("accent", "")).strip()) + '<div class="st">' + "".join(f"<div class='r'><b>{a}</b><span>{E(b)}</span></div>" for a, b in rows) + f'</div><div class="sd"><h4>주요 수치</h4>{side}</div>', src=src), s.get("chapter", s["label"]))
        elif t == "calendar":
            EV = [dict(e, d=_dt.date.fromisoformat(e["date"]) if e.get("date") else None) for e in s["events"]]; EV = [e for e in EV if not e["d"] or e["d"] >= TODAY]
            for e in EV: assert e["kind"] in KINDS, f"unknown event kind {e['kind']}"
            m = min([e["d"] for e in EV if e["d"] and e["kind"] != "holiday"], default=TODAY); m2 = (m.year + m.month // 12, m.month % 12 + 1)
            used = [k for k in KINDS if any(e["kind"] == k and e["d"] and (e["d"].year, e["d"].month) in ((m.year, m.month), m2) for e in EV)]
            lg = "".join(f'<span><i style="background:{KINDS[k][1]}"></i>{KINDS[k][0]}</span>' for k in used)
            nar = s["narration"]; assert len(nar) == 2, "calendar narration is [month view, event list]"
            add(page(hd("향후 일정", "ANT 주요 일정 달력", "미국 현지 날짜") + f'<div class="lg">{lg}</div><div class="mos">{month(EV, m.year, m.month)}{month(EV, *m2)}</div>', src=src, idx="1 / 2"), "향후 일정 달력", None, True, True, nar[0])
            L8 = [e for e in EV if e["kind"] not in ("deriv", "holiday")][:8]
            rows = "".join(f'<tr><td>{(("" if e["d"].year == TODAY.year or e["d"].year == TODAY.year + 1 and e["d"].month < 3 else f"{e['d'].year}. ") + f"{e['d'].month}월 {e['d'].day}일") if e["d"] else "미정"}</td><td><i style="background:{KINDS[e["kind"]][1]}"></i>{E(e["title"])}</td><td>{E(e.get("detail",""))}</td><td>{f"D-{(e['d']-TODAY).days}" if e["d"] else "–"}</td></tr>' for e in L8)
            add(page(hd("향후 일정", "일정별 세부 내용", "D-day는 한국 날짜 기준") + f'<div class="cal"><table>{rows}</table></div>', src=src, idx="2 / 2"), None, None, True, True, nar[1])
        elif t == "sources":
            rows = "".join(f"<tr><td>{E(a)}</td><td>{E(b)}</td><td>{E(c)}</td></tr>" for a, b, c in s["items"][:8])
            add(page(hd("자료 출처", "이번 브리핑의 근거 자료") + f'<div class="src"><table>{rows}</table></div>'), "출처")
        elif t == "cta":
            add(page('<div class="ct"><div class="a">구독과 알림 설정으로<br>매일 아침 받아보세요</div><p>앤트로픽 주가와 공시, 경쟁사 동향을 정리해 전해드립니다.</p><table><tr><td>월요일 ~ 토요일</td><td>데일리 브리핑: 전일 주가와 거래량, 주요 뉴스</td></tr><tr><td>일요일</td><td>주간 브리핑: 한 주의 흐름과 심층 분석</td></tr></table></div>'), "마무리")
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

ANIM = 2.6  # seconds of chart animation; the last frame then holds
def _shoot(html, i, box, dur):
    with sync_playwright() as p:
        b = p.chromium.launch(**BROWSER); pg = b.new_page(viewport={"width": W, "height": H})
        pg.set_content(html); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(200)
        seek = lambda ms: pg.evaluate(f"document.getAnimations().forEach(a=>{{a.pause();a.currentTime={ms}}})")
        seek(6000); pg.screenshot(path=os.path.join(OUTDIR, f"check_scene{i}.jpg"), type="jpeg", quality=85)
        pg.evaluate("document.body.className='hidebg'"); pg.screenshot(path=os.path.join(WORK, f"fg{i}.png"), omit_background=True)
        pg.evaluate("document.body.className='hidefg'"); pg.screenshot(path=os.path.join(WORK, f"bg{i}.png"))
        if box:
            d = os.path.join(WORK, f"art{i}"); os.makedirs(d, exist_ok=True); clip = dict(zip(("x", "y", "width", "height"), box))
            for kf in range(int(min(dur, ANIM) * FPS)):
                seek(kf * 1000 / FPS); pg.screenshot(path=os.path.join(d, f"{kf:05d}.png"), clip=clip)
        b.close()

def shots_and_film(seg, durs):
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(min(4, os.cpu_count() or 2)) as ex:
        list(ex.map(_shoot, [x["html"] for x in seg], range(len(seg)), [x["box"] for x in seg], durs))

def render(durs, seg):
    total = sum(durs); off = 0.0; parts = []; bar = os.path.join(WORK, "bar.png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"color=c=0xff6b3d:s={W}x6", "-frames:v", "1", bar], check=True)
    for i, d in enumerate(durs):
        tmp = os.path.join(WORK, f"tmp_s{i}.mp4"); fin = os.path.join(WORK, f"s{i}.mp4")
        extra = ["-framerate", str(FPS), "-i", os.path.join(WORK, f"art{i}", "%05d.png")] if seg[i]["box"] else []
        bx = seg[i]["box"]; base = f"[3:v]tpad=stop_mode=clone:stop_duration={d}[c];[b0][c]overlay=x={bx[0]}:y={bx[1]}[b];" if bx else "[b0]null[b];"
        fc = (f"[0:v]loop=-1:1,trim=duration={d},setpts=PTS-STARTPTS,fps={FPS}[b0];" + base +
              f"[1:v]format=rgba,loop=-1:1,trim=duration={d},setpts=PTS-STARTPTS,{"fade=in:st=0.1:d=0.35:alpha=1" if seg[i]["first"] else "null"}[f];"
              f"[2:v]loop=-1:1,trim=duration={d},setpts=PTS-STARTPTS[p];[b][f]overlay=x=0:y=0[v1];"
              f"[v1][p]overlay=x='-W+W*({off}+t)/{total}':y=H-6,{'fade=in:st=0:d=0.25,' if seg[i]['first'] else ''}{f'fade=out:st={d-0.25}:d=0.25,' if seg[i]['last'] else ''}format=yuv420p[v]")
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
    """Cover: date with weekday, change from the previous close, and the day's main headlines (the owner's own spec)."""
    lab, val = (C["thumb_change"] if C.get("thumb_change") else ["ANT 전일 대비", pct(MK["chg"], 2 if abs(MK["chg"]) < 9.995 else 1)])
    up = not str(val).startswith("-")   # the whole background shows the direction: red is up, blue is down
    bg = "linear-gradient(135deg,#d3202f 0%,#8f0f1e 100%)" if up else "linear-gradient(135deg,#1c5fe0 0%,#0c2f86 100%)"
    fg, mu, ln, col, acc = "#ffffff", "#ffe3e3" if up else "#dbe7ff", "#ffffff59", "#ffffff", "#ffe34d"
    rows = MK["H"][-30:]; v = [x[3] for x in rows]; lo, hi = min(v), max(v); w, h = 560, 270
    P = [((w - 40) * i / (len(v) - 1), h - 30 - (a - lo) / (hi - lo) * (h - 70)) for i, a in enumerate(v)]; l = " ".join(f"{x:.0f},{y:.0f}" for x, y in P)
    items = [str(x) for x in C.get("thumb_items") or [C["thumb_hook"]]][:3]; fs = min([88] + [int(1130 / (sum(.92 if ord(c) > 0x2000 else .5 for c in x))) for x in items])
    d = MK["day"] if "date_foot" not in C else TODAY
    date = C.get("thumb_date_text") or f"{d.month}월 {d.day}일 ({'월화수목금토일'[d.weekday()]})"
    li = "".join(f'<p style="color:{acc if n == 0 else fg}"><i></i>{E(x)}</p>' for n, x in enumerate(items))
    html = f"""<html><head><meta charset="utf-8"><style>*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1280px;height:720px;overflow:hidden;position:relative;font-family:'Pretendard';color:{fg};background:{bg};font-variant-numeric:tabular-nums;white-space:nowrap}}
.m{{position:absolute;right:44px;top:36px;display:flex;align-items:center;gap:14px;font-size:34px;font-weight:800;color:{mu}}}.m svg{{width:42px;height:42px}}
.d{{position:absolute;left:44px;top:22px;font-size:88px;font-weight:900;letter-spacing:-.04em;line-height:1.15}}
.v{{position:absolute;left:44px;top:136px}}.v small{{display:block;font-size:46px;font-weight:800;color:{mu};line-height:1.15}}.v b{{display:block;font-size:164px;font-weight:900;letter-spacing:-.05em;line-height:1.02;color:{col}}}
.c{{position:absolute;right:0;top:96px}}.l{{position:absolute;left:44px;right:44px;top:374px;border-top:4px solid {ln};padding-top:12px}}
.l p{{height:106px;display:flex;align-items:center;font-size:{fs}px;font-weight:900;letter-spacing:-.045em}}.l i{{width:14px;height:60px;border-radius:4px;background:currentColor;margin-right:24px}}</style></head><body>
<svg class="c" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><polygon points="0,{h} {l} {w-40},{h}" fill="{col}" fill-opacity=".15"/><polyline points="{l}" fill="none" stroke="{col}" stroke-width="10" stroke-linejoin="round" stroke-linecap="round"/><circle cx="{P[-1][0]:.0f}" cy="{P[-1][1]:.0f}" r="15" fill="#fff" stroke="{"#8f0f1e" if up else "#0c2f86"}" stroke-width="8"/></svg>
<div class="m">{LOGO}{NAME}</div><div class="d">{E(date)}</div><div class="v"><small>{E(lab)}</small><b>{E(val)}</b></div><div class="l">{li}</div></body></html>"""
    with sync_playwright() as p:
        b = p.chromium.launch(**BROWSER); pg = b.new_page(viewport={"width": 1280, "height": 720}); pg.set_content(html); pg.wait_for_timeout(300)
        wide = pg.evaluate("Math.max(...[...document.querySelectorAll('.l p')].map(e=>{const r=document.createRange();r.selectNodeContents(e);return r.getBoundingClientRect().right}))")
        assert wide <= 1250, f"cover headline too wide ({wide:.0f}px)"
        pg.screenshot(path=os.path.join(OUTDIR, "thumb.png")); b.close()

if __name__ == "__main__":
    if "--thumb" in sys.argv: os.makedirs(OUTDIR, exist_ok=True); thumbnail(); sys.exit()
    if STATS:
        print(f'{MK["day"]} close {MK["close"]:.2f} change {pct(MK["chg"])} volume {hangul_vol(MK["vol"])} vs 1-month average {MK["vol_vs"]:+.0f}%')
        for p in MK["P"]: print(f'{p["name"]} ({p["basis"]} {p["base"]:.2f}, {p["days"]} sessions): {pct(p["chg"],1)} high {p["high"]:.2f} low {p["low"]:.2f} average volume {hangul_vol(p["vol"])}')
        print("last closes", [(str(x[0]), x[3]) for x in MK["H"][-8:]]); sys.exit()
    seg = build_scenes()
    bad = [x["nar"] for x in seg if re.search(r"[0-9A-Za-z$%]", x["nar"])]
    assert not bad, f"narration must be Hangul only: {bad}"
    adur = tts([x["nar"] for x in seg])
    print("speech", round(sum(adur), 1), [round(x, 1) for x in adur], flush=True)
    durs = [round((a + (1.3 if x["first"] and x["last"] else .85 if x["first"] or x["last"] else .5)) * FPS) / FPS for a, x in zip(adur, seg)]
    shots_and_film(seg, durs); render(durs, seg); thumbnail()
    marks = []; t = 0.0
    for d, x in zip(durs, seg):
        if x["ch"]: marks.append(f"{int(t)//60:02d}:{int(t)%60:02d} {x['ch']}")
        t += d
    json.dump({"duration": round(sum(durs), 1), "chapters": marks}, open(os.path.join(OUTDIR, "info.json"), "w"), ensure_ascii=False, indent=1)
    print("OK", os.path.join(OUTDIR, "video.mp4"), round(sum(durs), 1), marks)
