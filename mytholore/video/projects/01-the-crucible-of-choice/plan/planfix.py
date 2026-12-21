from data_b import A
def rep(n,pairs):
    P=A[n]["plan"]
    for old,new in pairs:
        i=P.index(old); P[i:i+1]=new
rep(1,[(("0","clock"),[("0","clock"),("=5","prints")]),(("I'm the mason","mason"),[("=17","mason")]),(("If I built it","hammer"),[("=62","hammer"),(">=64","clock")]),(("Tick.#3","open"),[("=82","clock"),("=85","open")])])
rep(2,[(("And the wheel is","steps"),[("=60","steps")])])
rep(3,[(("It was warm in","people"),[("=63","people"),("=65","bandage")])])
rep(4,[(("Both of them burning","stand"),[("=5","stand"),("=5+12","ground")]),(("Heart rate's at","ground"),[]),(("Breathe.","palm"),[("=50","palm"),("=52","fork")])])
P=A[6]["plan"]; i=P.index(("There is no path!","snow")); 
rep(6,[(("Nah.","belt"),[("=4","belt")]),(("There is no path!","snow"),[("=25","snow")]),(("So I'll make one","boots"),[("=30","boots")]),(("There is no path...","snow"),[("=33","snow")]),
 (("There is no path!#5","snow"),[("=51","snow")]),(("So I'll make one#2","boots"),[("=56","boots")]),(("There is no path...#2","prints2"),[("=59","prints2")]),(("No map!","tread"),[("=61","tread")]),
 (("There is no path!#9","snow"),[("=72","snow")]),(("So I'll make one#3","boots"),[("=77","boots")]),(("There is no path...#3","prints2"),[("=80","prints2")]),(("Step one...","follow"),[("=82","machine"),("=83","follow")])])
rep(7,[(("The only question left","doorin"),[("=3","doorin"),("=4+7","ceiling")]),(("the way he'd meet","morning"),[("=31","morning")]),(("In the middle of#2","blade"),[("=50","blade"),("=52","flames")])])
rep(8,[(("Who's the judge","judge"),[("=2","dock")]),(("That's... me","dock"),[("=4","judge")]),(("That's you","judge"),[]),(("This trial","clockcourt"),[("=58","clockcourt"),("=59+9","court")]),(("Court will reconvene","clockcourt"),[("=77","gavel"),("=78+2","clockcourt")])])
rep(9,[(("no permission that","king"),[("=28","king")])])
rep(2,[(("But the potter put#2","leaving"),[("=22","wheel"),("But the potter put#2","leaving")])])
P=A[2]["plan"]; i=P.index(("=22","wheel")); x=P.pop(i); j=P.index(("Okay, cross-examine","table")); P.insert(j,x)
rep(5,[(("And when I lift","lift"),[("And when I lift","lift"),("=9+5","up")]),(("I'm the only one who'll","dance"),[("I'm the only one who'll","dance"),("=24+10","dark"),("=24+22","stars")]),(("Illusion","alone"),[("Illusion","piano"),("=27","fist"),("=27+7","alone")])])
rep(6,[(("=4","belt"),[("=3+1.5","belt")])])
rep(10,[(("I've been staring","sitdesk"),[("=3","noedge"),("=3+15","penhand"),("I've been staring","sitdesk")]),(("And a man who","dawn"),[("=29","sitdesk")]),(("END","last"),[("END","dawn"),("=33+19","last")])])
