"""Which video belongs to a Korean morning, by the US exchange calendar. Usage: python3 trading_day.py [YYYY-MM-DD]   (default: today in Korea)
The owner's rule (2027-01-01): market news only on a morning after a US session. Other mornings carry an interview or in-depth special. Sunday is the weekly."""
import datetime as dt, os, sys
# NYSE Group calendar of 2026-12-22 (nyse.com/trade/hours-calendars), observed dates. Early closes (day after Thanksgiving etc.) are sessions. Add 2030 when it is published.
HOLIDAYS = {
 "2027-01-01": "새해 첫날", "2027-01-18": "마틴 루서 킹 데이", "2027-02-15": "대통령의 날", "2027-03-26": "성금요일", "2027-05-31": "메모리얼 데이", "2027-06-18": "노예해방기념일 대체 휴일",
 "2027-07-05": "독립기념일 대체 휴일", "2027-09-06": "노동절", "2027-11-25": "추수감사절", "2027-12-24": "성탄절 대체 휴일",
 "2028-01-17": "마틴 루서 킹 데이", "2028-02-21": "대통령의 날", "2028-04-14": "성금요일", "2028-05-29": "메모리얼 데이", "2028-06-19": "노예해방기념일", "2028-07-04": "독립기념일",
 "2028-09-04": "노동절", "2028-11-23": "추수감사절", "2028-12-25": "성탄절",
 "2029-01-01": "새해 첫날", "2029-01-15": "마틴 루서 킹 데이", "2029-02-19": "대통령의 날", "2029-03-30": "성금요일", "2029-05-28": "메모리얼 데이", "2029-06-19": "노예해방기념일",
 "2029-07-04": "독립기념일", "2029-09-03": "노동절", "2029-11-22": "추수감사절", "2029-12-25": "성탄절"}
LAST = dt.date(2029, 12, 31); D1 = dt.timedelta(1)
READY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "specials_covered.txt")   # mornings whose special a project thread already makes

def session(d): return d.weekday() < 5 and str(d) not in HOLIDAYS
def kst_today(): return (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=9)).date()
def mode(d):
    """d: Korean date. The US session of the day before closes at 5:00 or 6:00 in the Korean morning of d."""
    if d > LAST: raise SystemExit("trading_day.py has no calendar after 2029: add the new NYSE holidays")
    if d.weekday() == 6: return "WEEKLY"
    if session(d - D1): return "DAILY"
    done = [x.split()[0] for x in open(READY, encoding="utf-8") if x.strip() and x[0] != "#"] if os.path.exists(READY) else []
    return "COVERED" if str(d) in done else "SPECIAL"
def next_daily(d):
    d += D1
    while mode(d) != "DAILY": d += D1
    return d
def closing(d):
    """Last words of a video published on the Korean morning of d: names the real day of the next market news."""
    n = next_daily(d)
    if n == d + D1: return "내일 아침 다시 뵙겠습니다."
    h = HOLIDAYS.get(str(d)); return (f"오늘 밤 미국 증시는 {h}로 휴장합니다. " if h else "") + f"다음 증시 뉴스는 {'월화수목금토일'[n.weekday()]}요일 아침에 전해드리겠습니다."

def release(d):
    """Owner's rule of 2027-01-01: on Saturdays videos go public at 9:00 Korean time, on other days at once."""
    return f'UPLOAD with privacy_status "private" and publish_at "{d}T09:00:00+09:00" (Saturday: public at 9:00 Korean time; if it is already past 8:55, upload as "public")' if d.weekday() == 5 else 'UPLOAD with privacy_status "public"'

if __name__ == "__main__":
    d = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else kst_today(); m = mode(d); s = d - D1
    while not session(s): s -= D1
    print(f"TODAY {d} MODE {m} | last US session {s} | next market news {next_daily(d)} | closing: {closing(d)}")
    print({"DAILY": "-> make and publish the daily market news.", "WEEKLY": "-> weekly edition.", "COVERED": "-> no new US close, and a project thread already makes today's special. Make and upload nothing.",
           "SPECIAL": "-> no new US close. Do NOT make market news. Prepare an interview or in-depth special for the owner's review (README, Specials)."}[m])
    if m == "DAILY": print(release(d) + ". SAFE MODE: private, without publish_at.")
