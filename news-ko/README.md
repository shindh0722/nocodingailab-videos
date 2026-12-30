# 오늘의 앤트로픽(ANT) 뉴스 — scene list edition

1. `bash setup.sh` prints `SETUP OK`.
2. `P=~/.cache/ant-news-ko/venv/bin/python`
3. `$P make_video.py --stats content.json` prints the price change, high, low and volume for 1 week, 1 month and 1 year (or since listing). Use these figures in the narration. Do not work them out by hand.
4. `$P make_video.py content.json outdir` builds `video.mp4`, `thumb.png`, `info.json` (duration, chapter lines) and one `check_sceneN.jpg` per segment. It prints `OK` at the end. A 4-minute video takes about 8 minutes, so run it in the background.

`content.json` follows `example_content.json`.

## Top level
- `edition`: `DAILY` or `WEEKLY`. Dates as in the example. `thumb_hook`: at most 16 Korean characters.
- `history`: every session since the listing on 2026-11-19 (or at least the last 13 months), oldest first: `[date, high, low, close, volume]`. Use `null` for a high or low that is not known. Copy the older rows from the newest content file in `../daily/`, add the new sessions, and check the last rows against the source.

## Scenes, in order
- `intro`, `market` (price and volume come from `history`; one extra chip; `note` at most 60 characters), `periods` (built from `history`).
- `board`: the day's headlines laid out as a list and read one by one, 1 to 4 items each. Use two boards for 5 to 8 items. `tag` at most 4 characters, `text` at most 32, `when` at most 10.
- `story`: 2 to 4 of the biggest items in detail. `headline` + `accent` at most 17 characters, `what` and `why` at most 62 characters each, chips with labels of at most 14 characters. `art`: `ring` (one percentage), `people` (initials, name, title, stat, label), `servers`, `lab`, `network`, `dna`.
- `calendar`: up to 5 dated events. `sources`: up to 8 rows. `cta`.

## Narration
- Hangul only: the build stops on digits, Latin letters, `$` or `%`. Write 쩜 for a decimal point (`이쩜오 퍼센트`), `오픈 에이아이`, `최고경영자`.
- Two anchors take turns segment by segment (each board item is a segment), so each text must stand alone.
- No photos or logos of real people or companies.
