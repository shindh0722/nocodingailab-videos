# 오늘의 앤트로픽(ANT) 뉴스 (Korean pipeline)

1. `bash setup.sh` prints `SETUP OK`.
2. `~/.cache/ant-news-ko/venv/bin/python make_video_ko.py content.json outdir` builds `video.mp4`, `thumb.png`, `info.json` and `check_scene*.jpg`. It prints `OK` at the end.

`content.json` follows `example_content_ko.json`. `edition` is `DAILY` or `WEEKLY`. Rules:
- All text on screen is Korean. `thumb_date` is like `12.30`, `date_short` like `12월 30일`.
- `headline` + `accent` together at most 18 Korean characters, `body` at most 120, chip labels at most 14, `thumb_hook` at most 18.
- `market.change` keeps its sign and `market.up` matches it. `closes` is oldest first, 5 to 10 points.
- `sections` has exactly 3 items and `narration` exactly 8 lines. `art` presets are the same as in `../pipeline/README.md`.
- Narration is for a text-to-speech voice: write every number and date in Hangul words, with 쩜 for a decimal point (`이쩜오 퍼센트`, `백오십 달러 삼십사 센트`, `십이월 삼십일`), and no digits, symbols or Latin letters (`오픈 에이아이`, `최고경영자`, `미국 증권거래위원회`).
- No photos or logos of real people or companies.
- Voices: two anchors alternate by narration line (female on lines 1, 3, 5, 7; male on 2, 4, 6, 8). Write each line so that it stands alone for its reader.
