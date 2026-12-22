import datetime as dt
import json
import math
import time

class Timer:
    def __init__(self, path, clock=time.time):
        self.path, self.clock = path, clock
        self.days = {}
        self.phase, self.left, self.start = 'focus', 1500, None
        self.minutes = 25
        self.notice = ''
        if path.exists():
            data = json.loads(path.read_text(encoding='utf8'))
            self.days, self.minutes = data['days'], data['minutes']
            self.phase, self.left, self.start = data['phase'], data['left'], data['start']
            self.notice = data['notice']

    def save(self):
        tmp = self.path.with_suffix('.tmp')
        tmp.write_text(json.dumps({k:vars(self)[k] for k in
            ('days','minutes','phase','left','start','notice')}),encoding='utf8')
        tmp.replace(self.path)

    @property
    def duration(self):
        return self.minutes*60 if self.phase=='focus' else 300

    def remaining(self):
        span = 0 if self.start is None else max(0,self.clock()-self.start)
        return max(0,math.ceil(self.left-span))

    def split(self, end):
        if self.start is None or self.phase!='focus': return
        at = self.start
        while at < end:
            day = dt.date.fromtimestamp(at)
            midnight = dt.datetime.combine(day+dt.timedelta(days=1),dt.time()).timestamp()
            stop = min(end,midnight)
            yield day.isoformat(),stop-at
            at = stop

    def totals(self):
        today = dt.date.fromtimestamp(self.clock()).isoformat()
        seconds,count = self.days.get(today,[0,0])
        total = sum(v[0] for v in self.days.values())
        if self.start is not None:
            for day,span in self.split(min(self.start+self.left,self.clock())):
                total += span
                if day==today: seconds += span
        return (seconds,count),(total,sum(v[1] for v in self.days.values()))

    def settle(self,now):
        end = min(self.start+self.left,max(now,self.start))
        for day,span in self.split(end):
            self.days.setdefault(day,[0,0])[0]+=span
        self.left = max(0,self.left-(end-self.start))
        self.start = None

    def update(self):
        if self.start is None or self.remaining(): return False
        end = self.start+self.left
        self.settle(end)
        if self.phase=='focus':
            self.days.setdefault(dt.date.fromtimestamp(end).isoformat(),[0,0])[1]+=1
            self.phase,self.notice='break','专注完成'
        else:
            self.phase,self.notice='focus','休息结束'
        self.left = self.duration
        self.save()
        return True

    def action(self,cmd):
        if self.update(): return
        if cmd=='toggle':
            if self.start is None: self.start=self.clock()
            else:self.settle(self.clock())
        elif cmd=='end':
            if self.start is not None:self.settle(self.clock())
            self.phase='focus'
            self.left=self.duration
        elif cmd=='length' and self.start is None and self.phase=='focus' and self.left==self.duration:
            self.minutes={25:45,45:50,50:15,15:25}[self.minutes]
            self.left=self.duration
        else:return
        self.notice=''
        self.save()

