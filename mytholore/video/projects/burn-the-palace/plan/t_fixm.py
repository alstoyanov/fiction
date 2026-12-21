# heard by ear in short windows: (song, id): (start, end) -> m_NN.json, so the second pass looks in the right place
import json,sys
S=sys.argv[1]
FIX={5:{2:(23.6,24.5),3:(55.5,59.2)},8:{3:(19.2,20.4),4:(40.3,43.1)},9:{3:(43.4,47.0),4:(47.0,49.7),5:(49.8,52.6)},
     10:{3:(17.7,18.6),4:(55.2,58.5),5:(58.6,60.8),6:(60.9,63.2),7:(63.3,65.4),8:(65.6,67.9)},
     11:{1:(13.6,15.6),2:(16.7,17.2),3:(37.1,39.8),4:(41.6,44.2),5:(45.7,48.7),6:(49.5,52.9),7:(53.0,55.3),8:(55.4,58.0),9:(59.3,62.7)}}
for n,f in FIX.items():
    p=f"{S}/bp/m_{n:02d}.json"; M=json.load(open(p))
    for k in M:
        if k["id"] in f: k["s"],k["e"]=f[k["id"]]
    json.dump(M,open(p,"w")); print(n,"fixed",len(f))
