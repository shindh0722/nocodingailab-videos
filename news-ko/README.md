# 오늘의 앤트로픽(ANT) 뉴스 — scene list edition

1. `bash setup.sh` prints `SETUP OK`.
2. `P=~/.cache/ant-news-ko/venv/bin/python`
3. `$P make_video.py --stats content.json` prints the price change, high, low and volume for 1 week, 1 month and 1 year (or since listing). Use these figures in the narration. Do not work them out by hand.
4. `$P make_video.py content.json outdir` builds `video.mp4`, `thumb.png`, `post.png` and `post.txt` (see Channel post), `info.json` (duration, chapter lines, YouTube hashtags and tags) and one `check_sceneN.jpg` per segment. It prints `OK` at the end. A 4-minute video takes about 5 minutes, so run it in the background.

## Is there market news today? Check this first (owner's rule of 2027-01-01, wins over the task text)
`python3 trading_day.py` (also printed by `setup.sh`) says what today's Korean morning carries. It knows the NYSE holidays to 2029. `DAILY` only when a US session closed since the day before, so Tuesday to Saturday, and not on the morning after a US holiday. A short session (day after Thanksgiving) counts.
- `MODE DAILY`: make and publish the daily as described below.
- `MODE COVERED`: a project thread already makes today's special. Make, push and upload nothing. Report one line.
- `MODE SPECIAL`: no market news: no daily content file, no push, no daily upload, no SAFE MODE edition. Make a special (next section).
- `MODE WEEKLY`: Sunday, the weekly edition.
- `make_video.py` refuses to build a daily on such a day (`NO DAILY ON ...`). Never work around it by changing the date or the edition. If the exchange closed on a day that is not in the list (for example a day of mourning), treat the next morning as `SPECIAL` too.

## Specials (mornings without a new US close)
The owner wants an interview or an in-depth analysis on those days. It is NOT published by itself: the owner looks first.
- Topic: one current subject that matters to ANT shareholders, from the last 7 days or coming up this week: a new interview or public statement by an Anthropic executive, a lock-up release, a hearing, a rival's launch, a chip or compute deal, earnings. Not a subject that a daily or an earlier special has covered in depth (look in `../daily/` and `/mnt/project-files/anthropic-news/`). If there is no new interview, make an in-depth analysis: the owner turned down an interview that was three weeks old.
- Length 3 to 5 minutes, same look, voices, checks and narration rules as the daily. Start from `/mnt/project-files/anthropic-news/special-amodei/builder/special.py` (usage in its first line): it imports `make_video.py` and brings its own scenes. Copy it, never change the original, and replace every scene and text. Prices come from the newest file in `../daily/`, with their date.
- Quotes: Korean caption with the original words, speaker, place and date, checked in two sources. No broadcast footage, photos or cloned voices. Mark analysis as `(분석)`. `투자 권유가 아닙니다` stays on screen.
- End with the sentence that `trading_day.py` prints after `closing:`. No post image.
- Save video, cover and builder in `/mnt/project-files/anthropic-news/special-YYYY-MM-DD/`. Report with the video and cover attached, the title, one line on the topic, and ask whether to publish. Upload (public) only when the owner says yes in that thread.
- `specials_covered.txt` lists dates that project threads already handle.

## Investment notice (asked for by the owner on 2027-01-01, every video)
`notice.py` holds one text, one look and one spoken version for the daily, the weekly and the specials: a full screen just before the closing scene, with two short spoken sentences, 4 to 5 seconds in all (the owner asked for that; the full text is only on screen and in the description), and small plain text in the bottom line of every screen (no box, no bright colour: the owner found that distracting). Change the wording only there.
- Daily and weekly: built in (`LIVE = True`, approved by the owner on 2027-01-01). Write nothing in the content for it.
- Specials: `import make_video as mv, notice`, then `notice.add(mv, add)` just before the last scene (`add` takes html, narration, chapter label). Use a pause of 0.85 instead of 1.3 seconds for it, so it stays under 5 seconds. Its own `page()` puts `투자 권유가 아닙니다` in the bottom line, as in the Amodei builder.
- YouTube description: when `info.json` has `notice` (for a special: `notice.DESCRIPTION`), put that whole text in the description instead of the shorter "투자 조언이 아닙니다" sentence of the task.

## YouTube tags (asked for by the owner on 2026-12-30, daily and weekly)
The owner chose this list after the task text was written, so use it instead of the hashtags and tags listed there.
- Last line of the description: the `hashtags` line from `info.json`, exactly as it is. YouTube shows the first three above the title, so keep the order.
- `tags` of the upload: the `tags` list from `info.json`, plus at most 3 names from that day's stories (e.g. `제미나이`). Nothing that is not in the video, and under 450 characters in total.

## Channel post (asked for by the owner on 2026-12-30, daily only)
The build also writes `post.png` (square summary image) and `post.txt` (its caption) for the channel's posts tab. The owner puts them there by hand, because no tool here can publish a post.
- Always write `post_items` in the content: 5 headlines, most important first, at most 24 characters each, factual, all covered in the video, and none that repeats one of the first two events of the calendar. `$P make_video.py content.json outdir --post` makes only these two files, in seconds. Look at the image.
- The owner wants the notice `투자 권유가 아닙니다` on every post. It is built into the image (yellow strip) and the caption: never remove or shorten it.
- Release the video first. Then copy `post.png` to `/mnt/project-files/anthropic-news/post/YYYY-MM-DD.png`, and in the report of STEP 5 attach it (`attached_outputs`) and add the text of `post.txt` in a code block, with `VIDEO_URL` replaced by the YouTube link. Add one line: `채널 게시물용 이미지와 글이에요. 이미지를 저장하고 글을 복사해서 올려 주세요.`
- If the video was uploaded as private, say that the post should wait until it is public. If the image fails, the video still goes out; say so in the report.

## Deadline: the daily must be on YouTube before 7:00 Korean time (the owner listens on the way to work)
The run starts at 6:05, five minutes after the US close in winter (6:00 Korean time; 5:00 in US summer time). Plan: run `setup.sh` in the background while you search; collect the news first (done by 6:22); read the closing price and volume last, just before writing the content (by 6:27), because price pages lag behind the close, and check that the date on the page is the session that has just ended; start the build by 6:32; upload by 6:45. If only the final volume is not settled yet, use the latest dated figure and say `잠정`. If the first price page still shows the day before, try the other sources and wait up to 5 minutes before you use SAFE MODE. Do not cut the checks to save time: a correct video at 7:10 is better than a wrong one at 6:50.

**Saturday: public at 9:00 Korean time** (owner's rule of 2027-01-01, market news and specials alike: people are still asleep earlier). Work at the usual time, then upload with `privacy_status` `private` and `publish_at` `YYYY-MM-DDT09:00:00+09:00`, so YouTube makes it public by itself. This wins over `public` in the task text. `trading_day.py` prints the exact values. Set the cover right after the upload as usual. In the report write `오전 9시에 자동으로 공개됩니다` and that the channel post should wait until then. If it is already past 8:55, upload as `public`. In SAFE MODE leave `publish_at` out. Tuesday to Friday stays before 7:00.

`content.json` follows `example_content.json`.

## Top level
- `edition`: `DAILY` or `WEEKLY`. Dates as in the example. `thumb_hook`: at most 14 Korean characters, a factual headline that names its subject.
- Cover (`thumb.png`), design and content chosen by the owner: a desk calendar with the date, the percent change with an arrow, and the share price line of the last month, red on an up day and blue on a down day, and 3 headlines. Date, change and line are filled in from the content; the calendar shows the Korean publishing date and the small label names the US session (`29일 미국장 마감`). Always write `thumb_items`: 3 headlines, most important first, at most 14 characters each, factual, all covered in the video. Do not set `thumb_design` (the default is the owner's choice). For the weekly edition set `thumb_week` (`[1, 1]` for 1월 1주차) and `thumb_change` (`["지난주 대비", "+3.1%"]`, the 1-week figure from `--stats`). `$P make_video.py content.json outdir --thumb` makes only the cover, in seconds.
- `history`: every session since the listing on 2026-11-19 (or at least the last 13 months), oldest first: `[date, high, low, close, volume]`. Use `null` for a high or low that is not known. Copy the older rows from the newest content file in `../daily/`, add the new sessions, and check the last rows against the source.

## Scenes, in order
- `intro` (`agenda`: 4 short lines), then `usmarket` (daily only, see below), `market` (price and volume come from `history`; one extra chip such as market value; `note` at most 60 characters), `periods` (built from `history`; `note` at most 45 characters).
- `usmarket`: two screens right after the intro, asked for by the owner on 2026-12-31, on top of the scene list in the task. Screen 1: S&P 500, Nasdaq, Dow, a comparison with ANT, and 2 or 3 `points` on what moved the market (at most 22 characters each). Screen 2: six sectors with their main stocks: four tied to Anthropic (chips, cloud, internet platforms, cybersecurity), then biotech and space, which the owner added. The layout, the sectors and the stocks are a fixed template in `usmarket.py`: change only the figures. Copy the scene from `example_content.json`.
  - `date` is the US session and must be the same one as the last row of `history`. `indices`: `[level, change in percent]`. `sox`: Philadelphia Semiconductor Index, `nbi`: Nasdaq Biotechnology Index, same form. `stocks`: change in percent by ticker, for the same session's close. `null` or a missing ticker is left out of the screen; never guess a figure or use one from during the session.
  - Official index pages, live and dated: `https://indexes.nasdaqomx.com/Index/Overview/SOX` and `.../NBI` (check that the date is the session's; the percentage is right, the point change can be off).
  - Where to find the rest quickly after the close: search `[서울데이터랩] 미국 증시 마감 <M월 D일>` (Seoul Shinmun, about 6:16; indices, `sox`, big stocks), `초이스경제 미국증시 반도체 사이버보안` (choicenews.co.kr, about 6:20 to 6:40; chip, Oracle and security stocks), and `S&P 500 closes <Month D YYYY>` (AP and Yahoo Finance). `뉴스핌 뉴욕증시 마감` (about 6:13) gives SpaceX and Alphabet. For biotech and space stocks, `https://www.judal.co.kr/usTheme/1034` (biotech), `.../1334` (space) and `.../1031` (big tech) show the time of the quotes: at 05:58 Korean time they are two minutes before the close. Use those only for stocks with no closing figure, and list their tickers in `near_close`: the screen then marks them `*마감 직전 시세`. Never call them closing prices. In US summer time every hour here is one hour earlier. Check the date in the text. Confirm the three indices in a second source. Quote pages (Yahoo, stockanalysis, fool.com) are often old stored copies: use them only when the page shows the right date. If a page is refused because of a limit, try it once more after the next step.
  - Do this lookup together with the ANT closing price, by 6:27. If only some stocks are found, show those. If a sector has none, it disappears by itself. If even the indices cannot be confirmed by 6:30, leave the whole scene out and say so in the report: it must never hold up the video.
  - `--stats` prints the sector figures; use them in the narration. `narration` is two texts: the indices with the reason (about 130 characters), then the sectors and how ANT did against them (about 170 characters). Do not repeat the indices in the `market` narration.
- `board`: the day's headlines laid out as a list and read one by one, 1 to 4 items each. Use two boards for 5 to 8 items. `tag` at most 4 characters, `text` at most 32, `when` at most 10.
- `story`: 2 to 4 of the biggest items in detail. `headline` at most 22 characters (`accent` is optional and is joined to it), `what`, `why` and `open` (what is still unknown) at most 65 characters each, 2 or 3 `chips` as key figures with labels of at most 16 characters. There are no pictures: `art`, `ring` and `people` are not used.
- `calendar`: a two-month calendar with coloured event days, then a list with D-days. The owner asked for this, so it replaces "up to 5 dated events" in the task. `events` holds `{date, kind, short, title, detail}`, oldest first. `date` is the US date, or `null` when it is not set. `kind`: `lockup`, `policy` (hearings, rulings, new rules), `earn`, `index`, `industry` (Nvidia CES or GTC, big rival launches), `deriv` (monthly options expiry, the third Friday), `holiday` (US market closed). `short` is the label in the day cell, at most 4 characters. `title` at most 16, `detail` at most 24. The list shows the first 8 events, without `deriv` and `holiday`. `narration` is two texts: one for the month view, one for the list.
  - Start from the events in the newest content file in `../daily/`. On every run, check each date again, drop what has passed, and add new hearings, lock-up releases, earnings, index changes, court dates and product events. Past events leave the screen by themselves.
  - Lock-up dates are counted from the prospectus and the share numbers are upper limits: say so. When a date is only expected, write `예상` or `미정` in `detail`. Never turn an estimate into a fixed date. Call an event by what it officially is: Nvidia on 5 January 2027 is a reported press and analyst event with Jensen Huang, not a CES keynote (he is not on the official keynote list).
- `sources`: up to 8 rows. `cta`: the builder writes its narration and table itself, daily and weekly, with the real day of the next market news. Whatever the task or the content says there is ignored. Do not write `내일 뵙겠습니다` in any other scene.

## Style (chosen by the owner)
The channel's profile picture (`logo.png`) is on the first and last screens, in the top bar and on the cover. Keep it. Small text must be easy to read on a phone.
This is a professional stock news programme. Screens look like a finance desk: charts with axes and dates, tables, plain dark background, one accent colour. Red means up and blue means down, as on Korean brokerage screens. No characters, cute props, emojis, jokes or teaser questions.
- Headlines are sober statements of fact: `구글 코드 유출, 오픈AI 상장 준비`, not `무슨 일?`.
- Narration sounds like a market news anchor: formal `-습니다` endings, terms such as `마감`, `전 거래일보다`, `상승`, `하락`, `웃돌았습니다`. No exclamation marks and no chatty lead-ins such as `한눈에 펼쳐보겠습니다` or `왜 중요할까요?`.

## Standing coverage (asked for by the owner)
Check these on every run, on top of the topics in the task. Give each at least one search.
- **Nvidia and AI chips**: product roadmap (Vera Rubin, Rubin Ultra, Feynman), shipments, delays, export rules, big events (CES, GTC), and Anthropic's compute deals with Nvidia, Broadcom, Google and Amazon. Link it to Anthropic's compute supply, cost and financing.
- **Rival models**: Google Gemini 4 (Neon, Carbon, Hydrogen and later), OpenAI, xAI and Meta launches, prices, benchmarks and usage share against the current Claude models.
Report news on them when there is any: a headline, or a story if it is one of the biggest items. If nothing is new, leave them out. Do not repeat an old story as new, and put the date of the fact on screen. When the effect on ANT is your analysis and not a reported fact, begin `why` with `(분석)` and say `분석이 가능합니다` or similar. Say whose figure a benchmark or cost claim is.

## Narration
- **Voice check, built in.** The speech model sometimes drops the end of a sentence. The build transcribes every spoken piece, compares it with the script and speaks it again when words are missing, then listens to the end of each segment in the finished video. It must print `VOICE CHECK OK`. On `VOICE CHECK FAILED` or `FILM CHECK FAILED` it stops: reword the sentences it names (longer, simpler sentences work best; avoid a very short last sentence) and build again. Never publish a video without `VOICE CHECK OK`.
- Hangul only: the build stops on digits, Latin letters, `$` or `%`. Write 쩜 for a decimal point (`이쩜오 퍼센트`), `오픈 에이아이`, `최고경영자`.
- Two anchors take turns segment by segment (each board item is a segment), so each text must stand alone.
- No photos or logos of real people or companies.
