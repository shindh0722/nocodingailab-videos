# Anthropic Daily/Weekly News pipeline

`python3 make_video.py content.json outdir` builds `outdir/video.mp4` (1080p, narrated), `outdir/thumb.png` (1280x720),
`outdir/info.json` (duration and chapter marks) and `outdir/check_scene*.jpg` (one still per scene for review).

Setup: `pip install --break-system-packages kokoro-onnx soundfile playwright` (plus `playwright install chromium` if no browser is present), ffmpeg on PATH.
The voice model is downloaded from GitHub on first run into `~/.cache/kokoro`.

`content.json` follows `example_content.json`. Rules:
- `narration` has exactly 8 lines: intro, market, glance, section 1, section 2, section 3, sources, call to action.
- `sections` has exactly 3 items (Leadership, Anthropic news, The competition). `art` is one of
  `people` (needs `people`: up to 2 cards), `ring` (needs `ring.value` like "80%" and `ring.label`), `servers` (optional `art_label`),
  `lab`, `dna`, `network`.
- `market.closes` is a list of [label, close] pairs, oldest first (5 to 10 points). `market.up` sets green/red.
- Keep `headline` + `accent` under about 34 characters, `body` under about 230 characters, chip labels under 28 characters,
  `thumb_hook` under about 34 characters.
- No photos or logos of real people or companies; the art is drawn by the script.

# Daily v2: scene list edition (owner's choice of 2027-01-02, follows the Korean channel's structure)

The DAILY edition is built with `make_video_v2.py` and `example_content_v2.json`. The weekly edition still uses `make_video.py`.

- `python3 make_video_v2.py --stats content.json` prints the ANT change, volume, the 1-week / 1-month / since-listing figures and the sector figures. Use these in the narration; do not work them out by hand.
- `python3 make_video_v2.py content.json outdir --stills` writes only `check_sceneN.jpg` (seconds). Without `--stills` it builds `video.mp4`, `thumb.png`, `info.json` (duration and chapter lines `MM:SS Label`) and the check images, and prints `OK`. A 5-minute video takes about 6 minutes to build.

Scenes, in order: intro, US market (2 screens), ANT market and filings, ANT over time, headline boards, deep dives, calendar (2 screens), sources, call to action.

Content (see the example):
- Top level as before, plus `date_iso` (`2027-01-02`, the edition date), `ipo_price` (83) and `history`: every session since the listing on 2026-11-19, oldest first, `[date, high, low, close, volume]` (`null` for an unknown high or low). Copy the older rows from the newest file in `../daily/` that has `history` (the `-ko-` files have it too), add the new sessions and check the last rows against the source.
- `market`: as in v1 (`price`, `change`, `up`, 3 `chips`, `note` on the newest SEC filing, `closes`, `chart_note`, `source`).
- `usmarket`: `date` (the US session, the same as the last row of `history`), `indices` (`sp500`, `nasdaq`, `dow`: `[level, change in percent]`), `sox` and `nbi` in the same form, `stocks` (change in percent by ticker: NVDA AVGO AMD, MSFT AMZN ORCL, GOOGL META, CRWD PANW FTNT, AMGN GILD VRTX, SPCX RKLB ASTS), `near_close` (tickers whose figure is a quote from just before the close), 2 or 3 `points` (at most 52 characters), `source`, `narration` (two texts: indices with the reason, then sectors and how ANT compares). A missing or `null` ticker is left out; never guess a figure. If the indices cannot be confirmed, leave `usmarket` out.
- `periods`: `source`, `note` (at most 100 characters), `narration`. The table and chart come from `history`.
- `headlines`: 4 to 8 items, most important first: `tag` (at most 9 characters), `text` (at most 62), `when` (`Dec 30`), `narration` (one or two sentences; the first begins "Here are today's top stories. One."). They are shown four to a board. `headline_sources`: one source line per board.
- `stories`: 2 or 3 deep dives: `label`, `chapter`, `headline` + `accent` (together at most 38 characters), `what`, `why`, `open` (at most 120 characters each), 3 `chips` (value at most 10 characters, label at most 30), `source`, `narration`. When `why` is analysis and not a reported fact, begin it with `(Analysis)` and say "That is our analysis" in the narration.
- `calendar`: `events` (`date` or `null`, `kind`: lockup, policy, earn, index, industry, deriv, holiday; `short` at most 8 characters, `title` at most 26, `detail` at most 38), oldest first, `source` (at most 80 characters), `narration` (two texts: month view, event list). Start from the events of the newest file in `../daily/`, check each date again and add new ones. Share counts of lock-up releases are upper limits: say so.
- `sources`: up to 8 rows `[topic, publishers, dates]`.
- `narration`: `intro`, `market`, `sources`, `cta`.

Voices: two anchors take turns segment by segment (each headline is a segment): a woman opens (Kokoro `af_bella`; `af_heart` put faint clicks into the speech and is not used), the man follows. A de-click filter runs on every line. Write each text so that it stands alone. Spell out numbers and dates, write acronyms with spaces (`I P O`, `S E C`, `F B I`, `A I`).
