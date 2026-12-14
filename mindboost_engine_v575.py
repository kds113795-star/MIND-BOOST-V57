import argparse
import subprocess
import sys
from pathlib import Path
from mindboost_smart_duration import (
    audio_duration, check_duration, TARGET_DURATION
)

def export_durations(path):
    import json
    raw = subprocess.check_output([
        "ffprobe", "-v", "error",
        "-show_entries",
        "format=duration:stream=codec_type,duration",
        "-of", "json", str(path)
    ], text=True, timeout=30)
    data = json.loads(raw)
    result = {"total": float(data["format"]["duration"])}
    for kind in ("video", "audio"):
        stream = next(s for s in data["streams"]
                      if s["codec_type"] == kind)
        result[kind] = float(stream["duration"])
    return result

def main():
    p = argparse.ArgumentParser()
    p.add_argument("source")
    p.add_argument("output")
    p.add_argument("--words")
    args = p.parse_args()

    d = audio_duration(args.source)
    status = check_duration(d)
    print("DUREE_VOIX", round(d, 2), flush=True)
    print(status, flush=True)

    if status != "DUREE_OK":
        print("ECART_CIBLE", round(TARGET_DURATION-d, 2))
        print("MONTAGE_BLOQUE")
        return 2

    engine = Path(__file__).with_name("mindboost_engine_v575_render.py")
    cmd = [sys.executable, str(engine), args.source, args.output]
    if args.words:
        cmd += ["--words", args.words]

    rc = subprocess.run(cmd).returncode
    if rc != 0:
        return rc
    durations = export_durations(Path(args.output)/"video.mp4")
    for name, d in durations.items():
        print("DUREE_EXPORT", name, round(d, 3))
    if any(check_duration(d) != "DUREE_OK"
           for d in durations.values()):
        print("EXPORT_HORS_CIBLE")
        return 3
    print("EXPORT_DUREE_VALIDEE")
    return 0

if __name__ == "__main__":
    sys.exit(main())
