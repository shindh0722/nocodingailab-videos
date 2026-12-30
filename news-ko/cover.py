"""Cover designs. Each shows the date in large type, the percent change with an arrow, and the share price line of the last month.
Red is up and blue is down. 1: dark market board. 2: desk calendar with up to 3 headlines (the owner's pick). 3: giant figure."""
FIT = """document.querySelectorAll('.fit').forEach(e=>{let f=parseFloat(getComputedStyle(e).fontSize);while(e.offsetWidth>+e.dataset.w&&f>30){f-=2;e.style.fontSize=f+'px'}})"""

def cover(design, rows, val, lab, date, chip, big, price, LOGO, NAME, items=()):
    up = not val.startswith("-"); v = [x[3] for x in rows]; vol = [x[4] for x in rows]; lo, hi = min(v), max(v)
    def pt(x0,x1,t,b): return [(x0+(x1-x0)*i/(len(v)-1), b-(a-lo)/((hi-lo) or 1)*(b-t)) for i,a in enumerate(v)]
    def L(P): return " ".join(f"{x:.1f},{y:.1f}" for x,y in P)
    def arr(w,c,extra=""): return f'<svg width="{w}" height="{w*140/132:.0f}" viewBox="0 0 132 140" {extra}><path d="M66 6 L126 70 H92 V134 H40 V70 H6 Z" fill="{c}" stroke="{c}" stroke-width="10" stroke-linejoin="round" transform="{"" if up else "rotate(180 66 70)"}"/></svg>'
    B="*{margin:0;padding:0;box-sizing:border-box}body{width:1280px;height:720px;overflow:hidden;position:relative;font-family:'Pretendard';font-variant-numeric:tabular-nums;white-space:nowrap;letter-spacing:-.04em}.a{position:absolute}.f{display:flex;align-items:center}.n{gap:12px;font-size:32px;font-weight:800;letter-spacing:-.01em}.n svg{width:42px;height:42px}"
    nm=f'{LOGO}<span>{NAME}</span>'
    # 1 전광판
    c,c2,gl=("#ff4356","#ff9aa3","#ff2d43") if up else ("#3f8cff","#a8cdff","#1f6bff")
    P=pt(-10,1150,455,632); mv=max(vol)
    bars="".join(f'<rect x="{x-17:.0f}" y="{720-q/mv*95:.0f}" width="34" height="{q/mv*95:.0f}" rx="3" fill="{c}" opacity=".30"/>' for (x,_),q in zip(P,vol))
    grid="".join(f'<line x1="0" x2="1280" y1="{y}" y2="{y}" stroke="#9db7e8" stroke-opacity=".10" stroke-width="2"/>' for y in range(90,720,90))+"".join(f'<line y1="0" y2="720" x1="{x}" x2="{x}" stroke="#9db7e8" stroke-opacity=".07" stroke-width="2"/>' for x in range(80,1280,120))
    ex,ey=P[-1]
    h1=f'''<style>{B}body{{background:radial-gradient(900px 620px at 96% 38%,{gl}66,transparent 70%),linear-gradient(160deg,#0a1226,#04070f);color:#fff}}</style>
    <svg class="a" style="left:0;top:0" width="1280" height="720"><defs><linearGradient id="g" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{c}" stop-opacity=".62"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></linearGradient><linearGradient id="s" x1="0" x2="1" gradientUnits="objectBoundingBox"><stop offset="0" stop-color="{c}" stop-opacity=".55"/><stop offset=".6" stop-color="{c}"/><stop offset="1" stop-color="{c2}"/></linearGradient><filter id="b" x="-20%" y="-40%" width="140%" height="180%"><feGaussianBlur stdDeviation="16"/></filter></defs>{grid}{bars}
    <polygon points="-10,720 {L(P)} {ex:.0f},720" fill="url(#g)"/><polyline points="{L(P)}" fill="none" stroke="{gl}" stroke-width="24" filter="url(#b)" stroke-linejoin="round"/><polyline points="{L(P)}" fill="none" stroke="url(#s)" stroke-width="13" stroke-linejoin="round" stroke-linecap="round"/>
    <circle cx="{ex}" cy="{ey}" r="46" fill="{c}" opacity=".30"/><circle cx="{ex}" cy="{ey}" r="20" fill="#fff" stroke="{c}" stroke-width="9"/></svg>
    <div class="a f" style="left:46px;top:22px;font-size:124px;font-weight:900;line-height:1.15;gap:24px">{date}<span style="font-size:70px;line-height:104px;min-width:104px;padding:0 16px;text-align:center;border-radius:20px;background:#fff;color:#070c18;letter-spacing:0">{chip}</span></div>
    <div class="a f n" style="right:44px;top:34px;color:#dbe6fb">{nm}</div>
    <div class="a f fit" data-w="1190" style="left:36px;top:160px;font-size:262px;font-weight:900;line-height:1.05;letter-spacing:-.06em;gap:34px"><span style="background:linear-gradient(180deg,{c2} 5%,{c} 72%);-webkit-background-clip:text;color:transparent;padding-right:14px">{val}</span>{arr(156,c)}</div>
    <div class="a" style="right:{1280-ex-70:.0f}px;top:{ey+46:.0f}px;font-size:54px;font-weight:900;letter-spacing:-.02em;text-shadow:0 2px 14px #000">{price}</div>'''
    # 2 달력
    c="#e0162b" if up else "#1457e6"; cd="#a90d1f" if up else "#0b3aa8"; tint="#ffe9e9" if up else "#e6eeff"
    P=pt(20,680,28,112); ex,ey=P[-1]
    h2=f'''<style>{B}body{{background:linear-gradient(120deg,{tint},#ffffff 75%);color:#0a0f1c}}</style>
    <div class="a" style="left:-140px;top:-120px;width:560px;height:1000px;background:{c};transform:rotate(9deg)"></div>
    <div class="a" style="left:44px;top:74px;width:440px;height:580px;border-radius:34px;background:#fff;box-shadow:0 34px 60px #0a0f1c59,0 6px 0 #d5dbe7,0 12px 0 #c3cbdb;transform:rotate(-2.5deg);text-align:center;overflow:hidden">
    <div style="height:166px;background:#0a0f1c;color:#fff;font-size:98px;font-weight:900;line-height:196px">{big[0]}</div><div style="font-size:318px;font-weight:900;line-height:.98;letter-spacing:-.07em;padding-right:20px;margin-top:-4px">{big[1]}</div><div style="font-size:74px;font-weight:900;color:{c};line-height:1;margin-top:-4px">{big[2]}</div></div>
    <svg class="a" style="left:84px;top:36px;transform:rotate(-2.5deg)" width="360" height="90">{"".join(f'<rect x="{x}" y="6" width="24" height="76" rx="12" fill="#e9edf5" stroke="#5a6680" stroke-width="5"/>' for x in (62,274))}</svg>
    <div class="a f n" style="right:44px;top:34px;color:#3b465e">{nm}</div>
    <div class="a" style="left:548px;top:88px;font-size:46px;font-weight:800;color:#3b465e;line-height:1.2">ANT {lab}</div>
    <div class="a f fit" data-w="696" style="left:538px;top:134px;font-size:200px;font-weight:900;line-height:1.05;letter-spacing:-.065em;color:{c};gap:14px"><span>{val}</span>{arr(88,c)}</div>
    <div class="a" style="left:544px;top:318px;width:694px;height:144px;border-radius:26px;background:#fff;box-shadow:0 16px 40px #0a0f1c26;overflow:hidden"><svg width="694" height="144"><defs><linearGradient id="g" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{c}" stop-opacity=".42"/><stop offset="1" stop-color="{c}" stop-opacity=".04"/></linearGradient></defs>{"".join(f'<line x1="0" x2="694" y1="{y}" y2="{y}" stroke="#dfe4ee" stroke-width="2"/>' for y in (48,96))}<polygon points="0,144 0,{P[0][1]:.0f} {L(P[:-1])} {ex-20:.0f},{ey:.0f} {ex-20:.0f},144" fill="url(#g)"/><polyline points="{L(P[:-1])} {ex-20:.0f},{ey:.0f}" fill="none" stroke="{c}" stroke-width="10" stroke-linejoin="round" stroke-linecap="round"/><circle cx="{ex-20:.0f}" cy="{ey:.0f}" r="13" fill="#fff" stroke="{c}" stroke-width="8"/></svg></div>
<div class="a" style="left:548px;top:478px;width:700px">{"".join(f'<div class="f" style="height:74px"><i style="width:12px;height:46px;border-radius:4px;background:{c};margin-right:18px;flex:none"></i><span class="f fit" data-w="664" style="flex:none;font-size:66px;font-weight:900;letter-spacing:-.05em;line-height:1.1">{x}</span></div>' for x in items)}</div>'''
    # 3 초대형 숫자
    P=pt(-10,1200,500,672); ex,ey=P[-1]
    h3=f'''<style>{B}body{{background:#fff;color:#0a0f1c}}</style>
    <div class="a" style="inset:0;background:linear-gradient(180deg,#fff 40%,{tint})"></div>
    <div class="a" style="left:0;top:0;width:1280px;height:158px;background:#0a0f1c"></div><div class="a" style="left:0;top:158px;width:1280px;height:12px;background:{c}"></div>
    <div class="a" style="left:44px;top:6px;font-size:124px;font-weight:900;color:#fff;line-height:1.16">{date} <span style="color:#ffd91a">({chip})</span></div><div class="a f n" style="right:40px;top:56px;color:#dbe6fb">{LOGO}<span style="line-height:1.25">{NAME.split()[0]}<br>앤트로픽 뉴스</span></div>
    <div class="a f fit" data-w="1190" style="gap:34px;left:30px;top:176px;height:318px;font-size:340px;font-weight:900;line-height:1;letter-spacing:-.075em;color:{c};transform:skewX(-7deg);transform-origin:0 100%;text-shadow:7px 9px 0 {cd}2e"><span>{val}</span>{arr(190,c)}</div>
    <svg class="a" style="left:0;top:0" width="1280" height="720"><polygon points="-10,720 {L(P)} {ex},720" fill="{c}"/><polygon points="{ex},720 {ex},{ey} 1290,{ey} 1290,720" fill="{c}"/><polyline points="{L(P)}" fill="none" stroke="#fff" stroke-width="26" stroke-linejoin="round"/><polyline points="{L(P)}" fill="none" stroke="#0a0f1c" stroke-width="12" stroke-linejoin="round" stroke-linecap="round"/><circle cx="{ex}" cy="{ey}" r="22" fill="#ffd91a" stroke="#0a0f1c" stroke-width="9"/></svg>'''
    return "<html><meta charset='utf-8'><body>" + (h1, h2, h3)[design - 1] + "</body></html>"
