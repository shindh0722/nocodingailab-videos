"""Text to speech with a listening check: every spoken piece is transcribed and compared with the script.
A piece whose beginning or end is missing, or that is far too short, is spoken again; the best take is kept."""
import glob, os, re, subprocess
from difflib import SequenceMatcher

NUM = "영일이삼사오육칠팔구"
def _read(n):
    n = int(n)
    if n == 0: return "영"
    out = ""
    for unit, name in ((10**8, "억"), (10**4, "만"), (1, "")):
        q, n = divmod(n, unit)
        if not q: continue
        part = ""
        for u, nm in ((1000, "천"), (100, "백"), (10, "십"), (1, "")):
            d, q = divmod(q, u)
            if d: part += ("" if d == 1 and nm else NUM[d]) + nm
        out += part + name
    return out
def jamo(s):
    """Script and transcript in one form: numbers in Hangul, no spaces or punctuation, split into letters so near-misses still match."""
    s = re.sub(r"(\d),(\d)", r"\1\2", s); s = re.sub(r"\d+", lambda m: _read(m.group()), s).replace("%", "퍼센트").replace("$", "달러")
    out = []
    for c in s:
        k = ord(c) - 0xAC00
        if 0 <= k < 11172: out += [chr(0x1100 + k // 588), chr(0x1161 + k % 588 // 28)] + ([chr(0x11A7 + k % 28)] if k % 28 else [])
    return "".join(out)

def judge(script, heard, seconds):
    """Returns (score 0..1, reason or ''). Score is the weakest of: whole piece, its beginning, its end."""
    a, b = jamo(script), jamo(heard); syl = len(re.findall("[가-힣]", script))
    if not b: return 0.0, "silent"
    cov = lambda x, y: sum(m.size for m in SequenceMatcher(None, x, y, autojunk=False).get_matching_blocks()) / max(1, len(x))
    n = min(len(a), 16)
    whole, head, tail = cov(a, b), cov(a[:n], b[:n + 8]), cov(a[-n:], b[-n - 8:])
    fast = syl / max(seconds, .01) > 10.5
    score = min(whole, head + .1, tail) - (.3 if fast else 0)
    why = "end missing" if tail < .6 else "beginning missing" if head < .5 else "words missing" if whole < .6 else "too short" if fast else ""
    return max(0.0, score), why

def ending(script, heard):
    """How much of the last 20 letters of the script is found at the very end of the transcript, 0..1."""
    a, b = jamo(script)[-20:], jamo(heard)[-28:]
    return sum(m.size for m in SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks()) / max(1, len(a))

class Ear:
    def __init__(self, cache, threads=4):
        import sherpa_onnx as so
        d = glob.glob(os.path.join(cache, "sherpa-onnx-zipformer-korean*", ""))[0]
        self.r = so.OfflineRecognizer.from_transducer(encoder=d + "encoder-epoch-99-avg-1.int8.onnx", decoder=d + "decoder-epoch-99-avg-1.onnx",
            joiner=d + "joiner-epoch-99-avg-1.int8.onnx", tokens=d + "tokens.txt", num_threads=threads)
    def __call__(self, a, sr):
        import numpy as np
        a = np.concatenate([np.zeros(int(.3 * sr), "float32"), a, np.zeros(int(.4 * sr), "float32")])
        st = self.r.create_stream(); st.accept_waveform(sr, a); self.r.decode_stream(st); return st.result.text
