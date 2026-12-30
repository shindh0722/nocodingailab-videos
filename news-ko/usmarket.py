"""US market scene, a fixed template chosen by the owner (2026-12-31): screen 1 the indices, screen 2 four sectors tied to Anthropic and two others (biotech, space). Only the figures change."""
import html as _html
INDICES = [("sp500", "S&P 500"), ("nasdaq", "나스닥 종합"), ("dow", "다우존스")]
# sector, tag, representative stocks, official index used for the sector figure (key in the scene) if there is one; otherwise the plain average of the stocks shown
SECTORS = [("반도체", "", [("NVDA", "엔비디아"), ("AVGO", "브로드컴"), ("AMD", "AMD")], "sox"),
           ("클라우드", "", [("MSFT", "마이크로소프트"), ("AMZN", "아마존"), ("ORCL", "오라클")], None),
           ("인터넷 플랫폼", "", [("GOOGL", "알파벳"), ("META", "메타")], None),
           ("사이버보안", "", [("CRWD", "크라우드스트라이크"), ("PANW", "팔로알토"), ("FTNT", "포티넷")], None),
           ("바이오·생명공학", "", [("AMGN", "암젠"), ("GILD", "길리어드"), ("VRTX", "버텍스")], "nbi"),
           ("우주", "", [("SPCX", "스페이스X"), ("RKLB", "로켓랩"), ("ASTS", "AST 스페이스모바일")], None)]
CSS = """<style>
.ux{position:absolute;left:72px;right:72px;top:306px;display:grid;grid-template-columns:repeat(3,1fr);gap:28px}
.ux div{background:#111b30;border:2px solid #26344f;border-top:8px solid var(--c);padding:22px 34px 24px}.ux span{display:block;font-size:38px;font-weight:700;color:#e6ecf7}.ux b{display:block;font-size:76px;font-weight:800;letter-spacing:-.03em;line-height:1.2}.ux em{font-style:normal;font-size:52px;font-weight:800;color:var(--c)}
.ub{position:absolute;left:72px;top:610px;width:1010px}.ub h4,.up h4{font-size:34px;font-weight:700;color:#ff8a63;margin-bottom:12px}
.ub .r{display:grid;grid-template-columns:270px 1fr 150px;align-items:center;height:62px;font-size:36px;font-weight:700}.ub .r u{display:block;position:relative;height:34px;text-decoration:none;border-left:0}.ub .r u:before{content:'';position:absolute;left:50%;top:-14px;bottom:-14px;width:2px;background:#5c6b88}.ub .r i{position:absolute;top:0;height:34px}.ub .r b{text-align:right}
.up{position:absolute;right:72px;top:610px;width:700px}.up p{font-size:38px;font-weight:600;line-height:1.35;border-top:2px solid #26344f;padding:15px 0;color:#e6ecf7}
.us{position:absolute;left:72px;right:72px;top:296px;display:grid;grid-template-columns:repeat(3,1fr);gap:26px}
.us .q{height:334px;border-radius:14px;overflow:hidden;background:#111b30}.us .h{display:flex;align-items:center;height:108px;padding:0 26px;white-space:nowrap;color:#fff;background:var(--b)}.us .h b{font-size:60px;font-weight:900;letter-spacing:-.055em}.us .h b.s{font-size:47px}.us .h i{font-style:normal;font-size:26px;font-weight:700;background:#0a0f1c66;border-radius:8px;padding:3px 10px;margin-left:14px}.us .h em{font-style:normal;margin-left:auto;font-size:60px;font-weight:900;letter-spacing:-.04em}
.us .t{height:226px;display:flex;flex-direction:column;justify-content:center;padding:0 26px}.us .t div{display:flex;align-items:center;justify-content:space-between;height:70px;white-space:nowrap}.us .t div+div{border-top:2px solid #26344f}.us .t span{font-size:40px;font-weight:600;letter-spacing:-.04em;color:#e6ecf7}.us .t b{font-size:46px;font-weight:800;letter-spacing:-.02em}
</style>"""
def E(s): return _html.escape(str(s), quote=False)
def sign(x, n=2): return f"{x:+.{n}f}%" if round(x, n) else f"{0:.{n}f}%"
def sectors(s):
    out = []; near = s.get("near_close", [])
    for name, tag, K, ix in SECTORS:
        T = [(k + ("*" if t in near else ""), float(s["stocks"][t])) for t, k in K if s["stocks"].get(t) is not None]
        v = (s.get(ix) or [None, None])[1] if ix else None
        if T or v is not None: out.append((name, tag, T, float(v) if v is not None else sum(x for _, x in T) / len(T)))
    return out
def screens(s, day, ant, up, dn):
    """Returns the two inner HTML blocks. day: the session shown for ANT; ant: ANT's change in percent."""
    assert s["date"] == str(day), f"usmarket is for {s['date']} but the ANT price is for {day}"
    for k, n in INDICES: assert abs(s["indices"][k][1]) < 13, f"check the {n} change"
    c = lambda x, n=2: "#93a3bf" if not round(x, n) else up if x > 0 else dn
    cards = "".join(f'<div style="--c:{c(s["indices"][k][1])}"><span>{n}</span><b>{s["indices"][k][0]:,.2f}</b><em>{"▲" if s["indices"][k][1] >= 0 else "▼"} {abs(s["indices"][k][1]):.2f}%</em></div>'.replace("&", "&amp;") for k, n in INDICES)
    B = [("앤트로픽(ANT)", ant)] + [(n, s["indices"][k][1]) for k, n in INDICES] + ([("반도체지수", s["sox"][1])] if s.get("sox") else [])
    m = max([abs(x) for _, x in B] + [.5])
    bars = "".join(f'<div class="r"><span>{E(n)}</span><u><i style="background:{c(x)};width:{abs(x)/m*48:.1f}%;{"left:50%" if x >= 0 else f"right:50%"}"></i></u><b style="color:{c(x)}">{sign(x)}</b></div>' for n, x in B)
    pts = "".join(f"<p>{E(x)}</p>" for x in s["points"][:3])
    one = CSS + f'<div class="ux">{cards}</div><div class="ub"><h4>ANT와 등락률 비교</h4>{bars}</div><div class="up"><h4>시장 배경</h4>{pts}</div>'
    band = lambda x: "#4a566e" if not round(x, 1) else "#cf2338" if x > 0 else "#1d5bdc"
    def tile(k, x): return f'<div><span>{E(k)}</span><b style="color:{c(x, 1)}">{sign(x, 1)}</b></div>'
    two = CSS + '<div class="us">' + "".join(f'<div class="q" style="--b:{band(v)}"><div class="h"><b{" class=s" if len(n) > 7 else ""}>{n}</b>{f"<i>{w}</i>" if w and len(n) < 7 else ""}<em>{sign(v, 1)}</em></div><div class="t">{"".join(tile(k, x) for k, x in T)}</div></div>' for n, w, T, v in sectors(s)) + "</div>"
    return one, two
