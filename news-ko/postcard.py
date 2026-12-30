"""Daily summary image for the YouTube channel's posts tab (square, 1080 px drawn at 2x) and its caption. Same colours and calendar as the cover."""
NOTICE = "정보 제공용이며, 투자 권유가 아닙니다."   # the owner wants this on every post, image and caption

def card(rows, val, close, lab, big, periods, news, events, LOGO, NAME):
    up = not val.startswith("-"); c = "#e0162b" if up else "#1457e6"; tint = "#ffe9e9" if up else "#e6eeff"
    v = [x[3] for x in rows]; lo, hi = min(v), max(v); W, H = 560, 150
    P = [(14 + (W - 40) * i / (len(v) - 1), H - 22 - (a - lo) / ((hi - lo) or 1) * (H - 46)) for i, a in enumerate(v)]
    L = " ".join(f"{x:.1f},{y:.1f}" for x, y in P); ex, ey = P[-1]
    arr = f'<svg width="62" height="66" viewBox="0 0 132 140"><path d="M66 6 L126 70 H92 V134 H40 V70 H6 Z" fill="{c}" stroke="{c}" stroke-width="10" stroke-linejoin="round" transform="{"" if up else "rotate(180 66 70)"}"/></svg>'
    def col(x): return "#e0162b" if x >= 0 else "#1457e6"
    per = "".join(f'<div class="p"><span>{n}</span><b style="color:{col(x)}">{x:+.1f}%</b></div>' for n, x in periods)
    nw = "".join(f'<div class="n"><i>{i}</i><span class="fit" data-w="916">{t}</span></div>' for i, t in enumerate(news, 1))
    ev = "".join(f'<div class="e"><b>{d}</b><span class="fit" data-w="510">{t}</span><em>{dd}</em></div>' for d, t, dd in events)
    return f'''<html><meta charset="utf-8"><style>*{{margin:0;padding:0;box-sizing:border-box}}body{{width:1080px;height:1080px;overflow:hidden;position:relative;font-family:Pretendard;font-variant-numeric:tabular-nums;white-space:nowrap;letter-spacing:-.035em;color:#0a0f1c;background:linear-gradient(120deg,{tint},#fff 75%)}}
    .a{{position:absolute}}.f{{display:flex;align-items:center}}h2{{font-size:36px;font-weight:900;color:{c};margin-bottom:4px}}
    .n,.e{{display:flex;align-items:center}}.n{{height:62px}}.n i{{font-style:normal;flex:none;width:46px;height:46px;border-radius:12px;background:{c};color:#fff;font-size:30px;font-weight:900;line-height:46px;text-align:center;margin-right:18px;letter-spacing:0}}.n span{{font-size:46px;font-weight:800;flex:none;letter-spacing:-.045em}}
    .p{{flex:1;text-align:center;font-size:28px;font-weight:700;color:#3b465e;line-height:1.2}}.p b{{display:block;font-size:42px;font-weight:900}}.p+.p{{border-left:2px solid #dfe4ee}}
    .e{{height:54px;font-size:38px}}.e b{{width:176px;font-weight:900}}.e span{{font-weight:700;flex:none}}.e em{{margin-left:auto;font-style:normal;font-weight:900;font-size:34px;color:#ffd91a}}</style><body>
    <div class="a" style="left:0;top:0;width:330px;height:458px;background:{c};clip-path:polygon(0 0,100% 0,78% 100%,0 100%)"></div>
    <div class="a" style="left:40px;top:46px;width:290px;height:336px;border-radius:26px;background:#fff;box-shadow:0 22px 40px #0a0f1c4d,0 5px 0 #d5dbe7,0 9px 0 #c3cbdb;transform:rotate(-2.5deg);text-align:center;overflow:hidden"><div style="height:98px;background:#0a0f1c;color:#fff;font-size:56px;font-weight:900;line-height:112px">{big[0]}</div><div style="font-size:176px;font-weight:900;line-height:.98;letter-spacing:-.07em;padding-right:12px">{big[1]}</div><div style="font-size:42px;font-weight:900;color:{c};line-height:1">{big[2]}</div></div>
    <svg class="a" style="left:66px;top:22px;transform:rotate(-2.5deg)" width="238" height="60">{"".join(f'<rect x="{x}" y="4" width="16" height="50" rx="8" fill="#e9edf5" stroke="#5a6680" stroke-width="4"/>' for x in (42, 180))}</svg>
    <div class="a f" style="right:40px;top:28px;gap:10px;font-size:30px;font-weight:800;color:#3b465e">{LOGO}<span>{NAME}</span></div>
    <div class="a" style="left:372px;top:82px;font-size:32px;font-weight:800;color:#3b465e">ANT {lab}, 전일 대비</div>
    <div class="a f fit" data-w="668" style="left:368px;top:114px;font-size:122px;font-weight:900;line-height:1.1;letter-spacing:-.06em;color:{c};gap:10px"><span>{val}</span>{arr}<span style="color:#0a0f1c;font-size:58px;letter-spacing:-.03em;margin-left:16px">${close:.2f}</span></div>
    <div class="a" style="left:372px;top:252px;width:668px;height:138px;border-radius:22px;background:#fff;box-shadow:0 12px 30px #0a0f1c26;overflow:hidden"><svg width="668" height="138" viewBox="0 0 {W} {H}" preserveAspectRatio="none"><polygon points="{P[0][0]:.0f},{H} {L} {ex:.0f},{H}" fill="{c}" opacity=".16"/><polyline points="{L}" fill="none" stroke="{c}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/><circle cx="{ex}" cy="{ey}" r="9" fill="#fff" stroke="{c}" stroke-width="6"/></svg><span class="a" style="left:22px;top:12px;font-size:26px;font-weight:700;color:#3b465e">최근 1개월 주가</span></div>
    <div class="a f" style="left:40px;top:410px;width:1000px;height:94px;border-radius:22px;background:#fff;box-shadow:0 8px 22px #0a0f1c1f">{per}</div>
    <div class="a" style="left:40px;top:514px">{'<h2>오늘의 주요 뉴스</h2>'}{nw}</div>
    <div style="position:absolute;left:0;bottom:50px;width:1080px;padding:0 40px;height:136px;background:#0a0f1c;color:#fff" class="f"><b style="width:176px;font-size:34px;font-weight:900;color:#ffd91a;line-height:1.3">다가오는<br>일정</b><div style="flex:1">{ev}</div></div>
    <div class="a" style="left:0;bottom:0;width:1080px;height:50px;background:#ffd91a;text-align:center;font-size:30px;font-weight:800;line-height:50px;letter-spacing:-.02em">{NOTICE}</div>
    </body></html>'''

def caption(date, wd, close, val, lab, news, events, hashtags):
    return "\n".join([f"{date} ({wd}) 오늘의 앤트로픽(ANT) 뉴스", "", f"ANT ${close:.2f} ({val}, {lab})", ""] + [f"{i}. {t}" for i, t in enumerate(news, 1)] +
        ["", "다가오는 일정"] + [f"- {d} {t}" for d, t, _ in events] + ["", "영상으로 보기: VIDEO_URL", "", NOTICE + " 투자 판단과 책임은 투자자 본인에게 있습니다.", "앤트로픽과 관련 없는 독립 채널입니다.", " ".join(hashtags.split()[:3])]) + "\n"
