"""Track .md (or plain lyrics .txt) -> lyrics.json.   python scripts/parse_lyrics.py <track> <project folder>"""
import json, pathlib, re, sys

TAG = re.compile(r"\[([^\]]+)\]")
SECTION = re.compile(r"^(intro|verse|pre-?chorus|chorus|final chorus|bridge|outro|hook|interlude|refrain)\b", re.I)

def voice_of(tag, current):
    t = tag.lower()
    if re.search(r"\b(both|duet|dual)\b", t): return "both"
    if "female" in t: return "female"
    if re.search(r"\bmale\b", t): return "male"
    if re.search(r"\b(choir|crowd|gang|chant)\b", t): return "choir"
    return current                                  # sound effects don't change the singer

def parse(path):
    text = pathlib.Path(path).read_text(encoding="utf-8-sig")
    block = re.search(r"^## 3\..*?^```[^\n]*\n(.*?)^```", text, re.S | re.M)
    if block: text = block.group(1)
    else:                                           # no such block: everything from the first tag to the first --- line
        text = text.replace("\\[", "[").replace("\\]", "]"); text = re.split(r"^---", text[max(text.find("["), 0):], flags=re.M)[0]
        if "[" not in text: sys.exit(f"No lyrics found in {path}")
    section, voice, cards = "", "lead", []
    for raw in text.splitlines():
        parts, pos = [], 0
        def add(text):
            if text.strip(): parts.append({"voice": voice, "text": text.strip()})
        for tag in TAG.finditer(raw):
            add(raw[pos:tag.start()]); pos = tag.end()
            if SECTION.match(tag[1]): section, voice = re.split(r":| [–—-] ", tag[1])[0].strip().lower(), voice_of(tag[1], "lead")
            else: voice = voice_of(tag[1], voice)
        add(raw[pos:])
        if parts:
            cards.append({"id": len(cards) + 1, "section": section, "parts": parts,
                          "sung": " ".join(p["text"] for p in parts)})
    return cards

if __name__ == "__main__":
    cards = parse(sys.argv[1]); out = pathlib.Path(sys.argv[2], "lyrics.json")
    if out.exists(): sys.exit(f"{out} exists (it may hold your edits). Delete it to parse again.")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(cards, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(cards)} lines -> {out}")
