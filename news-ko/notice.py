"""The "not investment advice" notice, one text and one look for every video (asked for by the owner on 2027-01-01).
Daily and weekly add it by themselves when LIVE is True. A special: `import notice`, notice.add(mv, add) just before its last scene, and its own page() puts BAR in the bottom line."""
LIVE = True   # approved by the owner on 2027-01-01
BAR = "투자 권유가 아닙니다"   # small plain text in the bottom line of every screen; the owner found a yellow box in the top bar too loud (2027-01-01)
TITLE = "투자 권유가 아닙니다"
LINES = [("정보 제공", "공개된 뉴스와 자료를 정리한 <b>정보 제공용</b> 콘텐츠입니다."),
         ("매매 권유 아님", "특정 종목의 <b>매수·매도를 권하지 않습니다.</b>"),
         ("정확성", "제작 시점 기준이며, <b>늦거나 틀린 내용</b>이 있을 수 있습니다."),
         ("책임", "투자 판단과 책임은 <b>투자자 본인</b>에게 있습니다."),
         ("독립 채널", "앤트로픽과 <b>관련 없는</b> 독립 채널입니다.")]
VOICE = "이 영상은 투자 권유가 아닙니다. 투자 판단과 책임은 본인에게 있습니다."   # the owner wants the whole scene to last 4 to 5 seconds (2027-01-02); the full text is only on screen and in the description
DESCRIPTION = "[투자 유의사항] 투자 권유가 아닙니다.\n" + "\n".join("- " + t.replace("<b>", "").replace("</b>", "") for _, t in LINES) + "\n- 음성은 AI로 만들었습니다."
CSS = """
.nt{position:absolute;left:72px;right:72px;top:150px}.nt h1{background:#ffe14d;color:#10182a;font-size:96px;font-weight:900;letter-spacing:-.03em;line-height:1;padding:34px 44px 36px}
.nt table{width:100%;margin-top:22px;border-collapse:collapse}.nt td{border-bottom:2px solid #26344f;height:114px;font-size:47px;font-weight:500;color:#e6ecf7;letter-spacing:-.02em}
.nt td:first-child{width:400px;color:#ffe14d;font-weight:700;font-size:42px}.nt td b{font-weight:800;color:#fff}
"""
def body(): return f'<div class="nt"><h1>{TITLE}</h1><table>' + "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in LINES) + "</table></div>"
def add(mv, add_scene): add_scene(mv.page(body()), VOICE, None)   # no chapter label: YouTube drops all chapters of a video when one is under 10 seconds
