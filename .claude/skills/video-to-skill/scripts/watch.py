#!/usr/bin/env python3
"""Watch a video: picture sheets with times on them + the words spoken. Free, no API keys, nothing is uploaded.

  python3 watch.py <file or link> <empty output folder> [--from SEC] [--to SEC] [--frames N]

Writes info.txt, sheet1.png, sheet2.png ... (read every one) and words.txt.
The first run installs yt-dlp and sherpa-onnx in ~/.cache/watch-video and downloads the speech model from GitHub.
"""
import argparse, glob, html, json, os, re, shutil, subprocess, sys, tarfile, urllib.request, venv, wave

HOME = os.path.expanduser("~/.cache/watch-video")
PY = f"{HOME}/env/bin/python"
MODEL = f"{HOME}/sherpa-onnx-whisper-small.en"
URL = "https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-small.en.tar.bz2"
NEED = ["small.en-encoder.int8.onnx", "small.en-decoder.int8.onnx", "small.en-tokens.txt"]


def run(*cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def setup():
    if not os.path.exists(f"{HOME}/env/ready"):
        venv.create(f"{HOME}/env", with_pip=True, clear=True)
        subprocess.run([PY, "-m", "pip", "install", "-q", "yt-dlp", "sherpa-onnx", "numpy"], check=True)
        open(f"{HOME}/env/ready", "w").close()


def get_model():
    if all(os.path.exists(f"{MODEL}/{n}") for n in NEED):
        return
    os.makedirs(MODEL, exist_ok=True)
    print("Downloading the speech model (first time only)", flush=True)
    with urllib.request.urlopen(URL) as r, tarfile.open(fileobj=r, mode="r|bz2") as t:
        for m in t:
            n = os.path.basename(m.name)
            if m.isfile() and n in NEED:
                with t.extractfile(m) as a, open(f"{MODEL}/{n}.part", "wb") as b:
                    shutil.copyfileobj(a, b)
                os.replace(f"{MODEL}/{n}.part", f"{MODEL}/{n}")


def captions(out):
    """Subtitle file to plain text without the repeated rolling lines."""
    f = sorted(glob.glob(f"{out}/v*.vtt"))
    if not f:
        return ""
    text, last = [], ""
    for block in open(f[0], encoding="utf-8").read().split("\n\n"):
        t = re.search(r"(?:(\d+):)?(\d+):(\d+)\.\d+ -->", block)
        if not t:
            continue
        for l in block.split("\n"):
            l = html.unescape(re.sub("<[^>]+>", "", l)).strip()
            if l and "-->" not in l and l != last:
                text.append(f"[{int(t[1] or 0) * 60 + int(t[2])}:{t[3]}] {l}")
                last = l
    return "\n".join(text)


def fetch(link, out):
    """Download the video; if the site blocks it, keep whatever captions and details came through."""
    y = [PY, "-m", "yt_dlp", "--no-playlist", "--no-warnings", "-q", "-R", "2", "--socket-timeout", "15", "-o", f"{out}/v.%(ext)s"]
    a = run(*y, "--skip-download", "--write-info-json", "--write-subs", "--write-auto-subs", "--sub-langs", "en,en-orig", "--sub-format", "vtt", "--", link)
    # Formats with picture and sound together come first (some TikTok formats are silent). The same video often sits on
    # several addresses and a network rule may allow only one, so try them one by one.
    both = []
    for f in glob.glob(f"{out}/v.info.json"):
        for x in json.load(open(f)).get("formats") or []:
            if x.get("vcodec") not in (None, "none") and x.get("acodec") not in (None, "none") and (x.get("height") or 0) <= 1280:
                both.append((x.get("format_note") == "watermarked", -(x.get("height") or 0), x["format_id"]))
    log = a.stderr
    for f in [x[2] for x in sorted(both)][:6] + ["bv*[height<=1280]+ba/b"]:
        r = run(*y, "-f", f, "--", link)
        vid = [v for v in glob.glob(f"{out}/v.*") if v.rsplit(".", 1)[1] in ("mp4", "webm", "mkv", "mov")]
        if r.returncode == 0 and vid:
            return vid[0], ""
        log += r.stderr
    return None, log.strip()[-500:]


def listen(wav, start):
    code = """
import sys, wave, numpy as np, sherpa_onnx as s
d, f, t0 = sys.argv[1], sys.argv[2], float(sys.argv[3])
r = s.OfflineRecognizer.from_whisper(encoder=d + "/small.en-encoder.int8.onnx", decoder=d + "/small.en-decoder.int8.onnx", tokens=d + "/small.en-tokens.txt", num_threads=4)
w = wave.open(f)
a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
for i in range(0, len(a), 16000 * 20):
    t = r.create_stream()
    t.accept_waveform(16000, a[i:i + 16000 * 22])
    r.decode_stream(t)
    m = int(t0 + i / 16000)
    print(f"[{m // 60}:{m % 60:02d}] {t.result.text.strip()}", flush=True)
"""
    r = run(PY, "-I", "-c", code, MODEL, wav, str(start))
    return r.stdout if r.returncode == 0 else ""


def main():
    p = argparse.ArgumentParser()
    p.add_argument("source"), p.add_argument("out")
    p.add_argument("--from", dest="a", type=float, default=0), p.add_argument("--to", dest="b", type=float, default=0)
    p.add_argument("--frames", type=int, default=0)
    o = p.parse_args()
    os.makedirs(o.out, exist_ok=True)
    if os.listdir(o.out):
        sys.exit("The output folder must be empty.")
    setup()
    video, note = (o.source, "") if os.path.exists(o.source) else fetch(o.source, o.out)
    info = []
    for f in glob.glob(f"{o.out}/v.info.json"):
        d = json.load(open(f))
        info += [f"{k}: {d.get(k)}" for k in ("title", "uploader", "upload_date", "duration", "view_count", "description")]
    said, how, seen = captions(o.out), "captions from the site", 0
    if video:
        q = run("ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type", "-of", "json", video)
        q = json.loads(q.stdout)
        end = min(o.b or 1e9, float(q["format"]["duration"]))
        span = end - o.a
        kinds = [s["codec_type"] for s in q["streams"]]
        if "video" in kinds:
            n = o.frames or int(min(72, max(24, span / 3)))
            draw = "drawtext=text='%{pts\\:hms\\:" + str(o.a) + "}':x=6:y=6:fontsize=26:fontcolor=white:box=1:boxcolor=black@0.7,"
            for d in (draw, ""):   # some ffmpeg builds have no text drawing
                r = run("ffmpeg", "-v", "error", "-y", "-ss", str(o.a), "-t", str(span), "-i", video, "-vf",
                        f"fps={n / span},scale=400:-2,{d}tile=6x2:padding=4", f"{o.out}/sheet%d.png")
                seen = len(glob.glob(f"{o.out}/sheet*.png"))
                if r.returncode == 0 and seen:
                    break
        if "audio" in kinds:
            get_model()
            run("ffmpeg", "-v", "error", "-y", "-ss", str(o.a), "-t", str(span), "-i", video, "-vn", "-ac", "1", "-ar", "16000", f"{o.out}/a.wav")
            heard = listen(f"{o.out}/a.wav", o.a)
            if heard:
                said, how = heard, "heard from the sound (small mistakes are normal)"
        info.append(f"range: {o.a:.0f}-{end:.0f} s, tracks: {', '.join(kinds)}")
    info.append(f"SEEN: {seen} picture sheets" if seen else "SEEN: nothing. Say that the picture was not watched.")
    info.append(f"WORDS: {how}" if said else "WORDS: none. Say that the sound was not heard.")
    if note:
        info.append("site said: " + note)
    open(f"{o.out}/info.txt", "w").write("\n".join(info) + "\n")
    open(f"{o.out}/words.txt", "w").write(said + "\n")
    print("\n".join(info))


main()
