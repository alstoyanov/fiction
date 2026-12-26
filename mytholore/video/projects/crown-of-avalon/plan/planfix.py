# shot plan corrections after the timings were known: long instrumental stretches split, slivers dropped
from data import A, P
def rep(n, old, new):
    p = A[n]["plan"]; o = P(old); i = next(j for j in range(len(p)) if p[j:j + len(o)] == o); p[i:i + len(o)] = P(new)
def add(n, after, new): p = A[n]["plan"]; i = p.index(P(after)[0]); p[i + 1:i + 1] = P(new)
add(1, "36:sunrise", "t232:land"); add(1, "48:dream", "t323:stones")
rep(2, "0:square 1:close 3:square", "0:wakes t18:square t36:close 3:square"); add(2, "17:slip", "t128:tourney"); add(2, "35:lords", "t217:kay")
add(3, "58:sunset", "t313:lake")
add(4, "48:gallery", "t186:shield t199:ride"); add(4, "58:embers", "t255:hall")
add(5, "39:throne", "t186:harp t199:window"); add(5, "61:lastrose", "t323:night")
add(6, "37:veil", "t224:isle"); add(6, "59:waits", "t361:camelot")
rep(8, "0:candle 1:mirror 3:mirror 4:gold", "0:mirror t17:candle 3:gold")
add(9, "1:silence", "t28:mordred"); add(9, "37:chairs", "t180:grief")
rep(10, "0:dawn 1:rain 3:dawn", "0:dawn 2:rain 3:dawn"); rep(10, "57:field", "57:sunset t249:field")
add(11, "1:shore", "t17:closing"); rep(11, "57:fade", "57:sleep t244:fade")
rep(12, "0:cave 1:cave", "0:cave t21:isle"); add(12, "47:isle", "t209:dawn")
add(2, "t217:kay", "t232:merlin")
rep(4, "22:arrive 23:forge 24:ride 26:gate 27:lance 28:joust", "22:arrive 24:ride 26:gate 28:joust")
