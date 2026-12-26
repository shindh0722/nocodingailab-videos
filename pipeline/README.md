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
