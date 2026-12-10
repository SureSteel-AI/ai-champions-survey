#!/usr/bin/env python3
"""Cut one ElevenLabs recording of the screen lines into one clip per screen.

  python3 tools/split_voice.py path/to/recording.mp3

Reads the lines (in order) from assets/voice-lines.json, lines each sentence up with the
pauses in the recording, cuts between screens, and writes assets/voice/<screen>.mp3."""
import json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
src = sys.argv[1]
lines = json.loads((ROOT / "assets" / "voice-lines.json").read_text())
keys = list(lines)

def sh(*a): return subprocess.run(a, capture_output=True, text=True)
dur = float(sh("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src).stdout)
log = sh("ffmpeg", "-i", src, "-af", "silencedetect=noise=-35dB:d=0.2", "-f", "null", "-").stderr
st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
segs, t = [], 0.0
for a, b in zip(st, en):
    if a - t > 0.05: segs.append((t, a))
    t = b
if dur - t > 0.05: segs.append((t, dur))

sents, owner = [], []
for k in keys:
    for x in re.split(r"(?<=[.!?])\s+", lines[k].strip()):
        if x: sents.append(x); owner.append(k)
n, m = len(sents), len(segs)
if m < n: sys.exit(f"Found {m} stretches of speech but the script has {n} sentences. Is this the right recording?")
rate = sum(b - a for a, b in segs) / sum(len(x) for x in sents)
INF = float("inf")
dp = [[INF] * (m + 1) for _ in range(n + 1)]; bk = [[0] * (m + 1) for _ in range(n + 1)]; dp[0][0] = 0
for i in range(1, n + 1):
    for j in range(i, m + 1):
        for k in range(i - 1, j):
            if dp[i - 1][k] == INF: continue
            c = dp[i - 1][k] + (sum(b - a for a, b in segs[k:j]) - len(sents[i - 1]) * rate) ** 2
            if c < dp[i][j]: dp[i][j], bk[i][j] = c, k
j, spans = m, []
for i in range(n, 0, -1):
    k = bk[i][j]; spans.append((segs[k][0], segs[j - 1][1])); j = k
spans.reverse()

out = ROOT / "assets" / "voice"; out.mkdir(exist_ok=True)
for key in keys:
    idx = [i for i, o in enumerate(owner) if o == key]
    a, b = max(0, spans[idx[0]][0] - 0.12), min(dur, spans[idx[-1]][1] + 0.25)
    sh("ffmpeg", "-y", "-loglevel", "error", "-i", src, "-ss", f"{a:.2f}", "-to", f"{b:.2f}",
       "-af", "afade=t=in:d=0.03,areverse,afade=t=in:d=0.08,areverse", "-ac", "1", "-b:a", "80k", str(out / f"{key}.mp3"))
    print(f"{key:9s} {a:6.2f} to {b:6.2f}  {lines[key][:60]}")
