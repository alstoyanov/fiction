import pathlib
p=pathlib.Path("scripts/proof.py"); s=p.read_text(encoding="utf-8")
a='"choir": ("CHOIR", "60E0FF", 335)}'
if a in s: p.write_text(s.replace(a,'"choir": ("CHOIR", "60E0FF", 335),\n        "lead": ("HIM", "50B4FF", 270), "crowd": ("CROWD", "FFC890", 400), "judge": ("JUDGE", "90FF90", 400), "robot": ("MACHINE VOICE", "FF90D0", 400)}'),encoding="utf-8",newline="\n")
