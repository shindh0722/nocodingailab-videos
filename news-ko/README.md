# 오늘의 앤트로픽(ANT) 뉴스 — scene list edition

1. `bash setup.sh` prints `SETUP OK`.
2. `P=~/.cache/ant-news-ko/venv/bin/python`
3. `$P make_video.py --stats content.json` prints the price change, high, low and volume for 1 week, 1 month and 1 year (or since listing). Use these figures in the narration. Do not work them out by hand.
4. `$P make_video.py content.json outdir` builds `video.mp4`, `thumb.png`, `info.json` (duration, chapter lines) and one `check_sceneN.jpg` per segment. It prints `OK` at the end. A 4-minute video takes about 6 minutes, so run it in the background.

`content.json` follows `example_content.json`.

## Top level
- `edition`: `DAILY` or `WEEKLY`. Dates as in the example. `thumb_hook`: at most 14 Korean characters, a factual headline that names its subject.
- `history`: every session since the listing on 2026-11-19 (or at least the last 13 months), oldest first: `[date, high, low, close, volume]`. Use `null` for a high or low that is not known. Copy the older rows from the newest content file in `../daily/`, add the new sessions, and check the last rows against the source.

## Scenes, in order
- `intro` (`agenda`: 4 short lines), `market` (price and volume come from `history`; one extra chip such as market value; `note` at most 60 characters), `periods` (built from `history`; `note` at most 45 characters).
- `board`: the day's headlines laid out as a list and read one by one, 1 to 4 items each. Use two boards for 5 to 8 items. `tag` at most 4 characters, `text` at most 32, `when` at most 10.
- `story`: 2 to 4 of the biggest items in detail. `headline` at most 22 characters (`accent` is optional and is joined to it), `what`, `why` and `open` (what is still unknown) at most 65 characters each, 2 or 3 `chips` as key figures with labels of at most 16 characters. There are no pictures: `art`, `ring` and `people` are not used.
- `calendar`: up to 5 events as `[date, event, detail]`. `sources`: up to 8 rows. `cta`.

## Style (chosen by the owner)
This is a professional stock news programme. Screens look like a finance desk: charts with axes and dates, tables, plain dark background, one accent colour. Red means up and blue means down, as on Korean brokerage screens. No characters, cute props, emojis, jokes or teaser questions.
- Headlines are sober statements of fact: `구글 코드 유출, 오픈AI 상장 준비`, not `무슨 일?`.
- Narration sounds like a market news anchor: formal `-습니다` endings, terms such as `마감`, `전 거래일보다`, `상승`, `하락`, `웃돌았습니다`. No exclamation marks and no chatty lead-ins such as `한눈에 펼쳐보겠습니다` or `왜 중요할까요?`.

## Narration
- Hangul only: the build stops on digits, Latin letters, `$` or `%`. Write 쩜 for a decimal point (`이쩜오 퍼센트`), `오픈 에이아이`, `최고경영자`.
- Two anchors take turns segment by segment (each board item is a segment), so each text must stand alone.
- No photos or logos of real people or companies.
