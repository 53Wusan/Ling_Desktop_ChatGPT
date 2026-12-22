import json, time, sqlite3, pathlib, datetime, contextlib, os, urllib.request, urllib.error, ssl, socket, psutil
P=pathlib.Path
HOME=P.home()/'.codex'
DATA=P(os.environ['LOCALAPPDATA'])/'LingDesktop'
DATA.mkdir(exist_ok=True)
cache={}
quota=(0,{})
def query(db,sql,args=()):
    with contextlib.closing(sqlite3.connect((HOME/db).as_uri()+'?mode=ro',uri=True,timeout=.4)) as c:
        return c.execute(sql,args).fetchall()

def read(path):
    global quota
    size=path.stat().st_size
    old=cache.get(path)
    if old and size==old['pos']: return old
    if not old or size<old['pos']:
        old=dict(pos=0,start=0,end=0,stage='',last=0)
    with path.open('rb') as f:
        # Skip historical tool output on first launch, then consume complete new lines.
        offset=max(old['pos'],size-3000000)
        # A single turn can span many MB of inline images. Recover its start
        # without decoding historical tool output into the resident process.
        if offset>old['pos'] and time.time()-path.stat().st_mtime<3600:
            import mmap
            with mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as history:
                event=history.rfind(b'"type":"event_msg","payload":{"type":"task_started"',old['pos'],size)
                if 0<=event<=offset+256:
                    offset=max(old['pos'],history.rfind(b'\n',0,event))
        f.seek(offset)
        if offset>old['pos']: f.readline()
        while f.tell()<size:
            line=f.readline()
            if not line.endswith(b'\n'): break
            old['pos']=f.tell()
            if len(line)>200000 or not any(x in line for x in (b'event_msg',b'response_item')): continue
            try:
                a=json.loads(line)
                t=datetime.datetime.fromisoformat(a['timestamp']).timestamp()
                b=a['payload']
                k=b.get('type')
            except (ValueError,KeyError,AttributeError): continue
            if a['type']=='event_msg':
                if k=='token_count':
                    q=b.get('rate_limits') or {}
                    if q.get('limit_id')=='codex' and q.get('primary') and t>quota[0]:
                        quota=t,q
                elif k=='task_started':
                    old.update(start=b.get('started_at') or t,end=0,stage='思考中')
                elif k in ('task_complete','turn_aborted','task_aborted'):
                    old.update(end=t,stage='已完成' if k=='task_complete' else '已中止')
                elif k=='exec_approval_request': old['stage']='等你确认'
            elif a['type']=='response_item' and not old['end']:
                if k in ('custom_tool_call','function_call'):
                    old['stage']='等你确认' if 'request_user_input' in b.get('name','') else '调用工具'
                elif k in ('reasoning','function_call_output','custom_tool_call_output'): old['stage']='思考中'
                elif k=='message' and b.get('role')=='assistant': old['stage']='回复中'
            old['last']=t
    cache[path]=old
    return old

def scan():
    now=time.time()
    rows=query('state_5.sqlite',"""select rollout_path,name,cwd from threads where archived=0
      and originator='Codex Desktop' order by updated_at desc limit 20""")
    tasks=[]
    for file,name,cwd in rows:
        path=P(file)
        try: r=read(path)
        except OSError: continue
        if r['start']:
            tasks.append(dict(r,id=path.stem,name=' '.join((name or P(cwd).name or 'Codex').split())[:60]))
    tasks.sort(key=lambda x:x['last'],reverse=True)
    active=[r for r in tasks if not r['end'] and now-r['last']<300]
    recent=[r for r in tasks if r['end'] and now-r['end']<25]
    stale=[dict(r,stage='暂无更新') for r in tasks if not r['end'] and 300<=now-r['last']<3600]
    try:
        errors=query('logs_2.sqlite',"""select count(*),max(ts) from logs where ts>=?
        and level in ('WARN','ERROR') and length(feedback_log_body)<3000
        and feedback_log_body like '%tls handshake eof%'""",(int(now-1800),))[0]
    except sqlite3.Error: errors=None
    return active,recent,stale,quota,errors

def probe():
    start=time.monotonic()
    try:
        with socket.create_connection(('chatgpt.com',443),timeout=5) as s:
            ip=s.getsockname()[0]
            with ssl.create_default_context().wrap_socket(s,server_hostname='chatgpt.com'):
                ms=round((time.monotonic()-start)*1000)
            nic=next((n for n,v in psutil.net_if_addrs().items() if any(a.address==ip for a in v)),'系统')
            return nic,ms
    except socket.gaierror: return 'DNS 异常',None
    except ssl.SSLError: return 'TLS 异常',None
    except TimeoutError: return '连接超时',None
    except OSError: return '连接失败',None

def limits(q):
    result=[]
    for key,minutes in [('primary',300),('secondary',10080)]:
        b=q.get(key) or {}
        left=(b.get('resets_at') or 0)-time.time()
        if b.get('window_minutes')!=minutes or left<=0 or b.get('used_percent') is None:
            result.append((None,'待更新'))
        else:
            m=int(left/60)+1
            result.append((max(0,100-b['used_percent']),f'{m//1440}天{m%1440//60}时' if m>=1440 else f'{m//60}时{m%60}分'))
    return result

