"""Mouse dwell, recovery and short encounters. All times are monotonic seconds."""
from dataclasses import dataclass

@dataclass
class Dwell:
    start:float|None=None
    outside:float|None=None
    through:bool=False
    alpha:float=1.
    last:float=0.
    def step(self,now,inside,protected=False):
        dt=min(.1,max(0,now-self.last))
        self.last=now
        if protected:
            self.start=self.outside=None
            self.through=False
        elif inside:
            self.outside=None
            if self.start is None:self.start=now
            if now-self.start>=1.35:self.through=True
        else:
            self.start=None
            if self.outside is None:self.outside=now
            if now-self.outside>=.15:self.through=False
        if self.through:self.alpha=max(.09,self.alpha-4.2*dt)
        else:self.alpha=min(1.,self.alpha+6*dt)
        return self.through,self.alpha

# 0..7 are the sitting cels, 8..15 the second sheet of drawn gestures.
GESTURES={
    'hello':((.15,4),(.35,8),(1.0,15),(1.18,8),(1.4,7),(1.6,4)),
    'yawn':((.25,4),(.50,9),(.85,10),(1.65,11),(2.0,10),(2.3,12),
            (2.56,14),(2.8,12),(3.1,5),(4.0,6)),
    'stretch':((.32,6),(.58,14),(.8,12),(1.05,14),(1.3,12),
               (2.1,13),(2.35,12),(2.7,8),(3.2,15),(3.5,8),(3.75,4)),
    'snuggle':((.20,4),(.42,5),(.85,6),(1.65,7),(1.96,6),(2.18,5),(2.4,4))
}
def gesture(name,age):
    return next((i for end,i in GESTURES[name] if age<end),None)
