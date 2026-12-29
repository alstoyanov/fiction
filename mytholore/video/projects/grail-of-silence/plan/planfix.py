# shot plan corrections after the timings were known: long instrumental stretches split, slivers dropped
from data import A, P
def rep(n, old, new):
    p = A[n]["plan"]; o = P(old); i = next(j for j in range(len(p)) if p[j:j + len(o)] == o); p[i:i + len(o)] = P(new)
def add(n, after, new): p = A[n]["plan"]; i = p.index(P(after)[0]); p[i + 1:i + 1] = P(new)
add(1, "0:hall", "t14:table"); add(1, "37:castle", "t163:hall")
add(2, "0:candles", "t14:window"); add(2, "36:fade", "t168:castle")
add(4, "0:oath", "t16:forest"); add(4, "37:door", "t205:abbey")
add(5, "0:dusk", "t13:hill")
add(6, "0:road", "t12:outside"); rep(6, "48:fade 50:shaft 52:stand", "48:fade 52:stand")
add(7, "37:fall", "t205:bridge")
add(8, "37:close", "t144:guin")
add(10, "0:dark", "t12:candle")
add(11, "0:city", "t13:fog"); add(11, "37:sky", "t205:witness")
