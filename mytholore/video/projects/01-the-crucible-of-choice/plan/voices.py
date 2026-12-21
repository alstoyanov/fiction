JUDGE=set([1,2,4,6,7,8,10,13,15,16,17,18,20,21,22,35,36,37,39,41,42,43,53,55,56,57,58,59,77,78]); ROBOT=set([1,2,3,4,5,6,7,82]); CHANT={61,62}
def voice(n,c):
    if n==8: return "judge" if c["id"] in JUDGE else "male"
    if n==6 and c["id"] in ROBOT: return "robot"
    if n in(1,6) and (c["sung"].startswith("(") or (n==6 and c["id"] in CHANT)): return "crowd"
    return "male"
