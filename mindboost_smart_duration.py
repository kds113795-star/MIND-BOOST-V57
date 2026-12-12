import json
import math
import subprocess
import sys

MIN_DURATION = 60.0
MAX_DURATION = 70.0
TARGET_DURATION = 67.5

def check_duration(d):
    if not math.isfinite(d) or d <= 0:
        raise ValueError("Duree invalide")
    if d <= MIN_DURATION:
        return "DUREE_TROP_COURTE"
    if d > MAX_DURATION:
        return "DUREE_TROP_LONGUE"
    return "DUREE_OK"

def audio_duration(path):
    raw = subprocess.check_output([
        "ffprobe", "-v", "error",
        "-select_streams", "a:0",
        "-show_entries", "stream=duration",
        "-of", "json", path
    ], text=True, timeout=30)
    streams = json.loads(raw)["streams"]
    if not streams:
        raise ValueError("Piste audio absente")
    return float(streams[0]["duration"])

if __name__ == "__main__":
    tests = [
        (57.37, "DUREE_TROP_COURTE"),
        (60.0, "DUREE_TROP_COURTE"),
        (60.01, "DUREE_OK"),
        (61.0, "DUREE_OK"),
        (64.99, "DUREE_OK"),
        (65, "DUREE_OK"),
        (67.5, "DUREE_OK"),
        (70, "DUREE_OK"),
        (70.01, "DUREE_TROP_LONGUE")
    ]
    for d, expected in tests:
        assert check_duration(d) == expected
        print("TEST_OK", d, expected)
    print("SMART_DURATION_9_TESTS_OK")
    d = audio_duration(sys.argv[1])
    print("DUREE_VOIX", round(d, 2))
    print(check_duration(d))
    print("ECART_CIBLE", round(TARGET_DURATION-d, 2))
    print("MODULE_V574_OK")
