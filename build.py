#!/usr/bin/env python3
"""Build dist/index.html: embeds the Sure Steel brand fonts and logo, and the
Supabase connection settings from config.json, into one self-contained page."""
import base64, json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent
BRAND = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "brand"

def face(family, weight, style, name):
    b64 = (BRAND / "fonts" / name).read_text().strip()
    return (f"@font-face{{font-family:'{family}';font-weight:{weight};font-style:{style};"
            f"font-display:swap;src:url(data:font/ttf;base64,{b64}) format('truetype')}}")

fonts = "\n".join([
    face("Lato", 300, "normal", "Lato-Light.b64"),
    face("Lato", 400, "normal", "Lato-Regular.b64"),
    face("Lato", 700, "normal", "Lato-Bold.b64"),
    face("Lato", 900, "normal", "Lato-Black.b64"),
    face("GeoSlab703", 800, "normal", "GeoSlab703.b64"),
])
logo = "data:image/png;base64," + (BRAND / "logo_web_b64.txt").read_text().strip()
config = json.loads((ROOT / "config.json").read_text())


def intro_audio(template):
    """Embed assets/intro.mp3 (the ElevenLabs recording) with caption cues.
    Cues come from assets/intro-cues.json if it exists; otherwise they are worked out
    by finding the pauses between the script's lines with ffmpeg."""
    mp3 = ROOT / "assets" / "intro.mp3"
    if not mp3.exists():
        return None
    lines = [l.replace("${BOT}", "Beam") for l in
             re.findall(r"`([^`]*)`", template.split("const INTRO_LINES = [", 1)[1].split("];", 1)[0])]
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp3)],
                           capture_output=True, text=True, check=True)
    duration = float(probe.stdout.strip())
    cues_file = ROOT / "assets" / "intro-cues.json"
    if cues_file.exists():
        cues = json.loads(cues_file.read_text())
    else:
        log = subprocess.run(["ffmpeg", "-i", str(mp3), "-af", "silencedetect=noise=-35dB:d=0.25", "-f", "null", "-"],
                             capture_output=True, text=True).stderr
        starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
        ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
        gaps = [(e - st, st, e) for st, e in zip(starts, ends) if st > 0.3 and e < duration - 0.3]
        # The longest pauses are the breaks between lines; a caption starts as each pause ends.
        cuts = sorted(g[2] - 0.15 for g in sorted(gaps, reverse=True)[:len(lines) - 1])
        if len(cuts) < len(lines) - 1:  # not enough pauses: space the lines by word count
            words = [len(l.split()) for l in lines]; total = sum(words); t = 0; cuts = []
            for w in words[:-1]:
                t += duration * w / total; cuts.append(t)
        cues = [{"t": round(t, 2), "text": l} for t, l in zip([0.0] + cuts, lines)]
        cues_file.write_text(json.dumps(cues, indent=2))
        print(f"wrote {cues_file}: check the caption times, edit if needed, and rebuild")
    audio = "data:audio/mpeg;base64," + base64.b64encode(mp3.read_bytes()).decode()
    return {"audio": audio, "duration": round(duration, 2), "cues": cues}

html = (ROOT / "src" / "template.html").read_text()
html = html.replace("__INTRO__", json.dumps(intro_audio(html)))
voice_dir = ROOT / "assets" / "voice"
clips = {f.stem: "data:audio/mpeg;base64," + base64.b64encode(f.read_bytes()).decode()
         for f in sorted(voice_dir.glob("*.mp3"))} if voice_dir.exists() else {}
html = html.replace("__VOICE__", json.dumps(clips or None))
html = html.replace("__FONTS__", fonts).replace("__LOGO__", logo).replace("__CONFIG__", json.dumps(config))
out = ROOT / "dist" / "index.html"
out.parent.mkdir(exist_ok=True)
out.write_text(html)
print(f"wrote {out} ({out.stat().st_size/1024:.0f} KB)")
