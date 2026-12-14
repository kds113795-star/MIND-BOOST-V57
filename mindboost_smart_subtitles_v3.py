import re
from PIL import ImageFont

MAX_WIDTH = 760
FONT = "DejaVuSans.ttf"

HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,DejaVu Sans,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,5,0,2,100,160,430,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

def correct(text):
    for old, new in [
        ("Q, R code", "QR code"),
        ("Oriez-vous", "Auriez-vous"),
        ("mineboustes", "MIND BOOST")
    ]:
        text = re.sub(re.escape(old), new, text, flags=re.I)
    return text

def fit(text):
    words = text.split()
    if not words or any(c in text for c in "{}\\"):
        raise ValueError("Texte invalide")
    for size in (64, 60, 56, 52, 48):
        font = ImageFont.truetype(FONT, size)
        def width(s):
            return font.getlength(s) + 10
        if width(text) <= MAX_WIDTH:
            return size, [text]
        pairs = [
            [" ".join(words[:i]), " ".join(words[i:])]
            for i in range(1, len(words))
            if not (words[i-1].casefold() == "mind" and re.match(r"(?i)^boost\b", words[i]))
        ]
        valid = [p for p in pairs
                 if max(map(width, p)) <= MAX_WIDTH]
        if valid:
            return size, min(valid, key=lambda p:
                             max(map(width, p)))
    raise ValueError("Sous-titre trop large : " + text)

def stamp(value):
    h, m, s, ms = map(int, re.split("[:,]", value))
    return (h*3600000+m*60000+s*1000+ms+5)//10

def ass_time(cs):
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02}:{s:02}.{cs:02}"

def convert_srt(srt):
    events = []
    previous_end = 0
    for block in re.split(r"\n\s*\n", srt.strip()):
        lines = block.splitlines()
        a, b = map(stamp, lines[1].split(" --> "))
        if a < previous_end or b <= a:
            raise ValueError("Timing invalide")
        text = correct(" ".join(" ".join(lines[2:]).split()))
        size, rows = fit(text)
        tag = r"{\fs" + str(size) + "}"
        body = tag + r"\N".join(rows)
        events.append(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},Default,,0,0,0,,{body}")
        previous_end = b
    return HEADER + "\n".join(events) + "\n"
