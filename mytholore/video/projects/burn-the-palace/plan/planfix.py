# shot plan corrections after the timings were known: long instrumental stretches split, very short shots dropped
from data import A
def rep(n, old, new):
    P = A[n]["plan"]; i = P.index(old); P[i:i + 1] = new
def add(n, after, new): P = A[n]["plan"]; i = P.index(after); P[i + 1:i + 1] = new
add(1, ("=2", "neck"), [("=2+13", "balcony")]); add(1, ("=68", "empty"), [("=70", "both")])
rep(2, ("=4", "gutter"), [("=2", "gutter"), ("=3+6", "tearing"), ("=4", "knees")]); rep(2, ("=6", "knees"), []); rep(2, ("=14", "oldturn"), []); add(2, ("=15", "rise"), [("=17", "oldturn")])
add(3, ("=1", "hall"), [("=3+6", "stairs")])
add(4, ("=1", "coffin"), [("=3", "bridge")]); add(4, ("=62", "graves"), [("=64", "sheets")])
add(5, ("=2", "gives"), [("=2+14", "windows")]); add(5, ("=67", "hammers"), [("=75", "windows")])
add(6, ("0", "ruins"), [("=2+6", "walking")]); rep(6, (">=42", "dockers"), [("=41+5", "dockers")])
add(7, ("=1", "type"), [("=3+5", "press")]); add(7, ("=70", "type"), [("=71", "stack"), ("=73", "walls"), (">=75", "type")])
add(8, ("=3", "edge"), [("=3+9", "rows")])
add(9, ("=2", "brother"), [("=2+10", "lightning")])
add(10, ("=2", "pages"), [("=3", "mill"), ("=3+19", "reads")]); rep(10, ("=59", "two"), []); rep(10, ("=66", "two"), [("=64", "two")])
add(11, ("=2", "ceiling"), [("=2+10", "tally")]); rep(11, ("=43", "trial"), []); rep(11, ("=58", "standing"), []); add(11, ("=62", "trial"), [("=62+10", "standing")])
rep(12, ("=56", "two"), []); add(12, ("=72", "dawn"), [("=74", "two")]); add(12, ("=77", "middle"), [("=79", "dawn")])
add(4, ("=3", "bridge"), [("=3+12", "sewing")]); add(6, ("=2+6", "walking"), [("=2+18", "hills")])
