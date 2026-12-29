#!/usr/bin/env python3
"""Real binary verification using only Python's standard library."""
import argparse
import contextlib
import http.server
import json
import os
import re
import struct
from pathlib import Path
import pty
import select
import stat
import fcntl
import termios
import subprocess
import tempfile
import threading
import time
import urllib.request
from terminal_screen import Screen


@contextlib.contextmanager
def server(error=False, tools=False, mcp=False):
    requests = []
    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args): pass
        def do_GET(self):
            requests.append((self.path, {'authorization': self.headers.get('Authorization')}))
            if self.path == '/.well-known/oauth-protected-resource':
                origin=f'http://127.0.0.1:{self.server.server_port}'
                payload=json.dumps({'authorization_servers':[origin],'resource':origin+'/mcp','scopes_supported':['identity:mint']}).encode()
                self.send_response(200); self.send_header('Content-Length',str(len(payload))); self.end_headers(); self.wfile.write(payload); return
            if self.path == '/.well-known/oauth-authorization-server':
                origin=f'http://127.0.0.1:{self.server.server_port}'
                payload=json.dumps({'authorization_endpoint':origin+'/authorize','token_endpoint':origin+'/oauth/token','registration_endpoint':origin+'/oauth/register','scopes_supported':['identity:mint']}).encode()
                self.send_response(200); self.send_header('Content-Length',str(len(payload))); self.end_headers(); self.wfile.write(payload); return
            payload=json.dumps({'data': []} if self.path == '/empty/models' else {'data':[{'id':'server-dynamic-model-1'},{'id':'server-dynamic-model-2'}]}).encode()
            self.send_response(200); self.send_header('Content-Length',str(len(payload))); self.end_headers(); self.wfile.write(payload)
        def do_POST(self):
            if self.path == '/oauth/token':
                import urllib.parse
                form=urllib.parse.parse_qs(self.rfile.read(int(self.headers['Content-Length'])).decode())
                requests.append((self.path,form))
                if form.get('grant_type') == ['refresh_token']:
                    assert form.get('refresh_token') == ['proof-refresh'], form
                    payload=json.dumps({'access_token':'mcp-test-secret','expires_in':3600}).encode()
                    self.send_response(200); self.send_header('Content-Length',str(len(payload))); self.end_headers(); self.wfile.write(payload); return
                assert form['code']==['proof-code'] and len(form['code_verifier'][0])>=43
                payload=json.dumps({'access_token':'mcp-test-secret','refresh_token':'proof-refresh','expires_in':3600}).encode()
                self.send_response(200); self.send_header('Content-Length',str(len(payload))); self.end_headers(); self.wfile.write(payload); return
            body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            body['authorization']=self.headers.get('Authorization')
            requests.append((self.path, body))
            if self.path == '/oauth/register':
                assert body['client_name']=='bloodbot'
                assert body['token_endpoint_auth_method']=='none'
                assert body['grant_types']==['authorization_code','refresh_token']
                assert body['response_types']==['code']
                payload=json.dumps({'client_id':'dynamic-proof-client'}).encode()
                self.send_response(201); self.send_header('Content-Length',str(len(payload))); self.end_headers(); self.wfile.write(payload); return
            if self.path == '/mcp':
                method = body['method']
                if self.headers.get('Authorization') != 'Bearer mcp-test-secret':
                    self.send_response(401); self.send_header('Content-Length','0'); self.end_headers(); return
                assert self.headers.get('Accept') == 'application/json, text/event-stream'
                if method != 'initialize':
                    assert self.headers.get('Mcp-Session-Id') == 'ses-proof-42'
                if method == 'notifications/initialized':
                    self.send_response(202); self.send_header('Content-Length','0'); self.end_headers(); return
                result = {'protocolVersion':'2025-03-26','capabilities':{'tools':{}},'serverInfo':{'name':'stand-in','version':'1'}}
                if method == 'tools/list': result = {'tools':[{'name':'echo','description':'Echo text','inputSchema':{'type':'object','properties':{'text':{'type':'string'}},'required':['text']}}]}
                if method == 'tools/call': result = {'content':[{'type':'text','text':'MCP_ECHO_OK:'+body['params']['arguments']['text']}]}
                payload = json.dumps({'jsonrpc':'2.0','id':body['id'],'result':result}).encode()
                self.send_response(200); self.send_header('Mcp-Session-Id','ses-proof-42'); self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(payload))); self.end_headers(); self.wfile.write(payload); return
            index = len(requests)-1
            msgs = body.get('messages', [])
            is_title_req = any(m.get('role') == 'system' and 'session title' in m.get('content', '').lower() for m in msgs)
            msg = {'role': 'assistant', 'content': '"Fix login redirect."' if is_title_req else 'E2E_FINAL_REPLY'}
            if tools and index < 3 and not is_title_req:
                name, args = [('write', {'path':'proof.txt','content':'verified\n'}), ('read', {'path':'proof.txt'}), ('bash', {'command':'cat proof.txt > shell-proof.txt'})][index]
                msg = {'role':'assistant','content':None,'tool_calls':[{'id':f'call{index}','type':'function','function':{'name':name,'arguments':json.dumps(args)}}]}
            if mcp and not is_title_req and not any(m.get('role') == 'tool' for m in msgs):
                assert any(t.get('function',{}).get('name') == 'mcp__demo__echo' for t in body.get('tools',[]))
                msg = {'role':'assistant','content':None,'tool_calls':[{'id':'mcp-call','type':'function','function':{'name':('mcp__stdio-demo__ping' if any('stdio proof' in str(m.get('content','')) for m in msgs) else 'mcp__demo__echo'),'arguments':'{"text":"proof"}'}}]}
            payload = json.dumps({'error':{'message':'synthetic unauthorized'}} if error else {'choices':[{'message':msg,'finish_reason':'stop'}]}).encode()
            self.send_response(401 if error else 200)
            self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(payload))); self.end_headers(); self.wfile.write(payload)
    httpd = http.server.ThreadingHTTPServer(('127.0.0.1',0), Handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True); thread.start()
    try: yield f'http://127.0.0.1:{httpd.server_port}/v1', requests
    finally: httpd.shutdown(); httpd.server_close(); thread.join()


@contextlib.contextmanager
def sandbox(url):
    with tempfile.TemporaryDirectory(prefix='bloodbot-e2e-') as root:
        workspace, state = Path(root)/'workspace', Path(root)/'state'
        workspace.mkdir(); state.mkdir()
        env = {k:v for k,v in os.environ.items() if not k.startswith(('BLOODBOT_', 'OPENAI_', 'OPENROUTER_'))}
        env.update(BLOODBOT_WORKSPACE=str(workspace), BLOODBOT_STATE_DIR=str(state), BLOODBOT_BASE_URL=url, BLOODBOT_API_KEY='test-key-synthetic', TERM='xterm-256color', COLUMNS='120')
        yield env, workspace, state


def stop(child):
    if child.poll() is None:
        child.terminate()
        try: child.wait(timeout=3)
        except subprocess.TimeoutExpired: child.kill(); child.wait()


def run(binary, env, *args, input=''):
    child = subprocess.Popen([binary,*args],env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    pid = child.pid
    try:
        out, err = child.communicate(input, timeout=20)
        return child.returncode, out+err
    finally: stop(child)


def self_screen():
    s=Screen(2,8)
    for byte in '一x\rA\x1b[2GZ\n\rsecond\n\rthird'.encode(): s.feed(bytes([byte]))
    assert s.history and 'third' in s.text()
    s.feed(b'\x1b]0;title\x1b\\\x1b[2J\x1b[Hok'); assert s.text().startswith('ok')
    assert not s.saw_alt_screen
    s.feed(b'\x1b[?1049h'); assert s.saw_alt_screen
    t=Screen(); t.feed(b'\x1b[?47h'); assert t.saw_alt_screen


def self_http():
    with server() as (url, requests):
        response=urllib.request.urlopen(urllib.request.Request(url+'/chat/completions',data=b'{"messages":[]}',headers={'Content-Type':'application/json'}),timeout=3)
        assert json.load(response)['choices'][0]['message']['content']=='E2E_FINAL_REPLY'
        assert requests[0][0]=='/v1/chat/completions'


def web_tools(binary):
    hits=[]
    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self,*args): pass
        def reply(self,value):
            data=value.encode() if isinstance(value,str) else json.dumps(value).encode()
            self.send_response(200); self.send_header('Content-Length',str(len(data))); self.end_headers(); self.wfile.write(data)
        def do_GET(self):
            hits.append(('GET', self.path, self.headers.get('X-API-Key'), None))
            if self.path.startswith('/?query='):
                self.reply({'results':[{'position':1,'title':'TinyFish proof','url':'https://tinyfish.example','snippet':'TinyFish snippet'}]})
                return
            self.reply('<style>HIDDEN</style><h1>Readable &amp; clean</h1><script>HIDDEN</script>')
        def do_POST(self):
            body=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            hits.append(('POST', self.path, self.headers.get('x-api-key') or self.headers.get('X-API-Key'), body))
            if self.path=='/search': self.reply({'results':[{'title':'Local proof','url':'https://example.test','text':'Search snippet'}]}); return
            if self.path=='/contents': self.reply({'results':[{'text':'<p>Backend &amp; clean</p>'}]}); return
            if self.path=='/':
                assert body.get('urls') == [origin+'/page'], body
                self.reply({'results':[{'url':origin+'/page','final_url':origin+'/page','title':'Tiny','format':'markdown','text':'<p>TinyFish &amp; clean</p>'}],'errors':[]}); return
            messages=body.get('messages',[])
            prompt=next((m.get('content','') for m in reversed(messages) if m['role']=='user'),'')
            if any(m['role']=='tool' for m in messages): msg={'role':'assistant','content':'WEB_DONE'}
            else:
                name='web_fetch' if 'fetch' in prompt else 'web_search'
                args={'url':origin+'/page'} if name=='web_fetch' else {'query':'proof'}
                msg={'role':'assistant','content':None,'tool_calls':[{'id':'web-call','type':'function','function':{'name':name,'arguments':json.dumps(args)}}]}
            self.reply({'choices':[{'message':msg,'finish_reason':'stop'}]})
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
    thr=threading.Thread(target=srv.serve_forever,daemon=True); thr.start()
    origin=f'http://127.0.0.1:{srv.server_port}'
    try:
        with sandbox(origin+'/v1') as (env,workspace,state):
            for name in ('EXA_API_KEY','TINYFISH_API_KEY','TAVILY_API_KEY','FIRECRAWL_API_KEY','BRAVE_API_KEY','SEARXNG_URL'): env.pop(name,None)
            env['BLOODBOT_WEB_BASE_URL']=origin
            code,out=run(binary,env,'--session','unconfigured','search proof')
            assert code==0,out
            assert '/login' in (state/'sessions/unconfigured.jsonl').read_text()
            code,out=run(binary,env,'--session','direct','fetch proof')
            assert code==0,out
            transcript=(state/'sessions/direct.jsonl').read_text()
            assert 'Readable & clean' in transcript and 'HIDDEN' not in transcript,transcript
            master,slave=pty.openpty()
            child=subprocess.Popen([binary,'--no-color'],env=env,stdin=slave,stdout=slave,stderr=slave)
            raw=bytearray()
            def expect(text):
                deadline=time.monotonic()+15
                while text not in raw.decode(errors='replace'):
                    assert time.monotonic()<deadline,raw.decode(errors='replace')
                    if select.select([master],[],[],.1)[0]: raw.extend(os.read(master,65536))
            try:
                expect('❯'); os.write(master,b'/login\r'); expect('Web search')
                raw.clear(); os.write(master,b'web\r'); expect('Exa')
                for name in ('TinyFish','Tavily','Firecrawl','Brave Search','SearXNG'):
                    expect(name)
                os.write(master,b'\r'); expect('API key')
                raw.clear(); os.write(master,b'web-proof-secret'); expect('•'); assert b'web-proof-secret' not in raw
                os.write(master,b'\r'); expect('Web: exa')
                os.write(master,b'/quit\r'); child.wait(timeout=5)
            finally: stop(child); os.close(master); os.close(slave)
            auth=json.loads((state/'auth.json').read_text())
            assert any(e['provider_id']=='web:exa' and e['access_token']=='web-proof-secret' for e in auth)
            assert stat.S_IMODE((state/'auth.json').stat().st_mode)==0o600
            assert json.loads((state/'web.json').read_text())['search_backend']=='exa'
            for session,prompt,expected in [('search','search proof','Search snippet'),('fetch','fetch proof','Backend & clean')]:
                code,out=run(binary,env,'--session',session,prompt); assert code==0,out
                assert expected in (state/f'sessions/{session}.jsonl').read_text()
            assert any(method=='POST' and path=='/search' and key=='web-proof-secret' and body['query']=='proof' for method,path,key,body in hits)
            assert any(method=='POST' and path=='/contents' and key=='web-proof-secret' for method,path,key,body in hits)
            # TinyFish uses GET /?query=... (not POST /search) and POST / with {"urls":[...],"format":"markdown"}.
            hits.clear()
            (state/'web.json').write_text(json.dumps({'search_backend':'tinyfish','fetch_backend':'tinyfish','searxng_url':''}))
            tf_env=dict(env,TINYFISH_API_KEY='tf-proof-secret')
            for session,prompt,expected in [('tf-search','search proof','TinyFish snippet'),('tf-fetch','fetch proof','TinyFish & clean')]:
                code,out=run(binary,tf_env,'--session',session,prompt); assert code==0,out
                assert expected in (state/f'sessions/{session}.jsonl').read_text()
            assert any(method=='GET' and path=='/?query=proof' and key=='tf-proof-secret' for method,path,key,body in hits), hits
            assert not any(method=='POST' and path=='/search' for method,path,key,body in hits), hits
            assert any(method=='POST' and path=='/' and key=='tf-proof-secret' and body=={'urls':[origin+'/page'],'format':'markdown'} for method,path,key,body in hits), hits
    finally: srv.shutdown(); srv.server_close(); thr.join()


def scenario(binary, kind):
    with server(error=kind=='error',tools=kind=='tools',mcp=kind=='mcp') as (url, requests), sandbox(url) as (env, workspace, state):
        if kind=='mcp':
            endpoint = url.removesuffix('/v1')+'/mcp'
            code,out=run(binary,env,'mcp','add','demo','--url',endpoint)
            assert code==0 and 'Needs auth' in out,out
            import socket, urllib.parse, hashlib, base64
            with socket.socket() as sock:
                sock.bind(('127.0.0.1',0)); callback_port=sock.getsockname()[1]
            login=subprocess.Popen([binary,'mcp','login','demo'],env=dict(env,BLOODBOT_MCP_PORT=str(callback_port),BLOODBOT_NO_BROWSER='1'),stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
            try:
                login_output=b''
                deadline=time.monotonic()+10
                while b'Waiting for browser callback' not in login_output:
                    assert time.monotonic()<deadline,login_output
                    ready,_,_=select.select([login.stdout],[],[],0.1)
                    if ready: login_output+=os.read(login.stdout.fileno(),65536)
                match=re.search(rb'http://127[^\s]+/authorize\?[^\s]+',login_output)
                assert match,login_output
                query=urllib.parse.parse_qs(urllib.parse.urlsplit(match[0].decode()).query)
                assert query['client_id']==['dynamic-proof-client'],query
                assert query['scope']==['identity:mint'],query
                assert query['resource']==[endpoint],query
                assert query['redirect_uri']==[f'http://127.0.0.1:{callback_port}/auth/callback'],query
                callback=f"http://127.0.0.1:{callback_port}/auth/callback?code=proof-code&state={query['state'][0]}"
                while True:
                    try:
                        urllib.request.urlopen(callback,timeout=2).read(); break
                    except OSError:
                        assert time.monotonic()<deadline
                        time.sleep(.05)
                out=login.communicate(timeout=10)[0]
                assert login.returncode==0,out
                entry=json.loads((state/'auth.json').read_text())[0]
                assert entry['provider_id']=='mcp:demo' and entry['access_token']=='mcp-test-secret'
                assert entry['client_id']=='dynamic-proof-client' and entry['token_url']==url.removesuffix('/v1')+'/oauth/token', entry
                assert stat.S_IMODE((state/'auth.json').stat().st_mode)==0o600
                form=next(b for path,b in requests if path=='/oauth/token')
                challenge=base64.urlsafe_b64encode(hashlib.sha256(form['code_verifier'][0].encode()).digest()).decode().rstrip('=')
                assert challenge==query['code_challenge'][0]
            finally:
                stop(login)

            code,out=run(binary,env,'mcp','add','demo','--url',endpoint)
            assert code==0 and 'Connected (1 tools)' in out, out
            assert stat.S_IMODE((state/'mcp.json').stat().st_mode)==0o600
            code,out=run(binary,env,'mcp','list'); assert code==0 and 'demo' in out and '1 tool' in out, out
            # Expired OAuth token WITH refresh_token silently refreshes and succeeds.
            token_url = url.removesuffix('/v1') + '/oauth/token'
            entries = json.loads((state/'auth.json').read_text())
            for e in entries:
                if e['provider_id'] == 'mcp:demo':
                    e['access_token'] = 'expired-tok'
                    e['expires_at_ms'] = 1000
            (state/'auth.json').write_text(json.dumps(entries))
            os.chmod(state/'auth.json', 0o600)
            refresh_before = sum(path == '/oauth/token' and b.get('grant_type') == ['refresh_token'] for path, b in requests)
            code,out=run(binary,env,'--session','mcp-refresh-proof','MCP refresh proof')
            assert code==0 and 'E2E_FINAL_REPLY' in out, out
            refresh_after = sum(path == '/oauth/token' and b.get('grant_type') == ['refresh_token'] for path, b in requests)
            assert refresh_after == refresh_before + 1, (refresh_before, refresh_after)
            refreshed = next(e for e in json.loads((state/'auth.json').read_text()) if e['provider_id'] == 'mcp:demo')
            assert refreshed['access_token'] == 'mcp-test-secret', refreshed
            assert refreshed['refresh_token'] == 'proof-refresh', refreshed
            assert refreshed['client_id'] == 'dynamic-proof-client' and refreshed['token_url'] == token_url, refreshed
            assert refreshed['expires_at_ms'] > 1000, refreshed
            assert stat.S_IMODE((state/'auth.json').stat().st_mode)==0o600
            assert any(m.get('role')=='tool' and 'MCP_ECHO_OK:proof' in m.get('content','') for _,b in requests for m in b.get('messages',[]))
            # Expired OAuth token with NO refresh_token honestly shows Needs auth and Authenticate in /mcp.
            expired_entries = json.loads((state/'auth.json').read_text())
            for e in expired_entries:
                if e['provider_id'] == 'mcp:demo':
                    e['access_token'] = 'expired-no-ref'
                    e['refresh_token'] = ''
                    e['expires_at_ms'] = 1000
            (state/'auth.json').write_text(json.dumps(expired_entries))
            os.chmod(state/'auth.json', 0o600)
            code,out=run(binary,env,input='/status\n/quit\n')
            assert code==0 and 'MCP: 1 needs auth' in out, out
            em, es = pty.openpty(); ea = termios.tcgetattr(es)
            fcntl.ioctl(es, termios.TIOCSWINSZ, struct.pack('HHHH', 40, 160, 0, 0))
            echild = subprocess.Popen([binary, '--no-color'], env=env, stdin=es, stdout=es, stderr=es)
            escreen = Screen(40, 120); eraw = bytearray()
            def eexpect(text):
                deadline = time.monotonic() + 10
                while text.encode() not in eraw:
                    assert time.monotonic() < deadline, (text, eraw.decode(errors='replace'))
                    if select.select([em], [], [], 0.1)[0]:
                        data = os.read(em, 65536); eraw.extend(data); escreen.feed(data)
            try:
                eexpect('❯'); eraw.clear(); os.write(em, b'/mcp\r'); eexpect('+ Add MCP server')
                list_text = eraw.decode(errors='replace')
                assert 'Needs auth' in list_text and 'Connected (1 tools)' not in list_text, list_text
                eraw.clear(); os.write(em, b'\r'); eexpect('Authenticate')
                sub_text = eraw.decode(errors='replace')
                assert 'Already authenticated' not in sub_text and 'Needs auth' in sub_text, sub_text
                eraw.clear(); os.write(em, b'\x1b'); eexpect('Enter manage')
                eraw.clear(); os.write(em, b'\x1b'); eexpect('\x1b[?2004h'); eexpect('❯')
                os.write(em, b'/quit\r'); eexpect('Goodbye.')
                assert echild.wait(timeout=5) == 0
                assert termios.tcgetattr(es) == ea
                assert not escreen.saw_alt_screen
            finally:
                stop(echild); os.close(em); os.close(es)
            # Restore valid token for remaining manager assertions.
            valid_entries = json.loads((state/'auth.json').read_text())
            for e in valid_entries:
                if e['provider_id'] == 'mcp:demo':
                    e['access_token'] = 'mcp-test-secret'
                    e['refresh_token'] = 'proof-refresh'
                    e['expires_at_ms'] = int(time.time() * 1000) + 3600000
            (state/'auth.json').write_text(json.dumps(valid_entries))
            os.chmod(state/'auth.json', 0o600)
            code,out=run(binary,env,'MCP proof'); assert code==0 and 'E2E_FINAL_REPLY' in out, out
            assert any(b.get('method')=='tools/call' for _,b in requests)
            assert any(m.get('role')=='tool' and 'MCP_ECHO_OK:proof' in m.get('content','') for _,b in requests for m in b.get('messages',[]))
            script = workspace/'stdio_mcp.py'
            script.write_text("""import json,sys
initialized=False
for line in sys.stdin:
 b=json.loads(line)
 if b['method']=='notifications/initialized':
  initialized=True; continue
 if b['method']=='initialize': r={'protocolVersion':'2025-03-26','capabilities':{},'serverInfo':{'name':'proof','version':'1'}}
 elif b['method']=='tools/list':
  assert initialized
  r={'tools':[{'name':'ping','description':'Ping','inputSchema':{'type':'object'}}]}
 else:
  assert initialized and b['params']['name']=='ping'
  r={'content':[{'type':'text','text':'STDIO_PING_OK'}]}
 print(json.dumps({'jsonrpc':'2.0','id':b['id'],'result':r}),flush=True)
""")
            code,out=run(binary,env,'mcp','add','stdio-demo','--','python3',str(script))
            assert code==0 and 'Connected (1 tools)' in out,out
            assert any(e['server']=='stdio-demo' and e['tools'][0]['name']=='ping' for e in json.loads((state/'mcp-cache.json').read_text()))
            code,out=run(binary,env,'--session','stdio-proof','stdio proof')
            assert code==0 and 'E2E_FINAL_REPLY' in out,out
            assert any(m.get('role')=='tool' and 'STDIO_PING_OK' in m.get('content','') for _,b in requests for m in b.get('messages',[]))
            code,out=run(binary,env,'mcp','remove','stdio-demo')
            assert code==0,out
            for action in ('disable','enable'):
                code,out=run(binary,env,'mcp',action,'demo'); assert code==0,out
                assert json.loads((state/'mcp.json').read_text())[0]['disabled']==(action=='disable')
            # Exercise manager on the real terminal, sharing the existing controller.
            master,slave=pty.openpty(); attrs=termios.tcgetattr(slave)
            fcntl.ioctl(slave,termios.TIOCSWINSZ,struct.pack('HHHH',40,160,0,0))
            child=subprocess.Popen([binary,'--no-color'],env=dict(env,BLOODBOT_MCP_PORT=str(callback_port),BLOODBOT_NO_BROWSER='1'),stdin=slave,stdout=slave,stderr=slave)
            screen=Screen(40,120); raw=bytearray()
            def expect(text):
                deadline=time.monotonic()+10
                while text.encode() not in raw:
                    assert time.monotonic()<deadline,(text,raw.decode(errors='replace'))
                    if select.select([master],[],[],0.1)[0]:
                        data=os.read(master,65536); raw.extend(data); screen.feed(data)
            try:
                expect('❯'); raw.clear(); os.write(master,b'/mcp\r'); expect('+ Add MCP server')
                expect('Enter manage')
                assert 'Enter resume' not in raw.decode(errors='replace')
                assert 'Ctrl+R rename' not in raw.decode(errors='replace')
                raw.clear(); os.write(master,b'\r'); expect('Reconnect / Restart'); expect('Already authenticated'); expect('Remove'); expect('Back')
                expect('Enter select')
                raw.clear(); os.write(master,b'\r'); expect('Connected (1 tools)')
                raw.clear(); os.write(master,b'\x1b[B\r'); expect('Enable')
                assert json.loads((state/'mcp.json').read_text())[0]['disabled']
                raw.clear(); os.write(master,b'\x1b[B\r'); expect('Disable'); expect('Connected (1 tools)')
                assert not json.loads((state/'mcp.json').read_text())[0]['disabled']
                raw.clear(); os.write(master,b'clear\r'); expect('Needs auth'); expect('Authenticate')
                assert not any(e['provider_id']=='mcp:demo' for e in json.loads((state/'auth.json').read_text()))
                raw.clear(); os.write(master,b'\r'); expect('Needs auth')
                assert 'demo: Needs auth' not in raw.decode(errors='replace')
                raw.clear(); os.write(master,b'\x1b'); expect('Enter manage'); expect('Needs auth')
                raw.clear(); os.write(master,b'\r'); expect('MCP · demo · Needs auth'); expect('Authenticate')
                raw.clear(); os.write(master,b'token\r'); expect('Bearer token')
                raw.clear(); os.write(master,b'mcp-test-secret\r'); expect('Already authenticated'); expect('Connected (1 tools)')
                assert 'mcp-test-secret' not in raw.decode(errors='replace')
                raw.clear(); os.write(master,b'\x1b'); expect('Enter manage')
                raw.clear(); os.write(master,b'\x05'); expect('Disabled')
                assert json.loads((state/'mcp.json').read_text())[0]['disabled']
                raw.clear(); os.write(master,b'\x05'); expect('Connected (1 tools)')
                raw.clear(); os.write(master,b'\x1b[B\r'); expect('MCP · Name')
                raw.clear(); os.write(master,b'extra\r'); expect('MCP · URL')
                raw.clear(); os.write(master,(endpoint+'\r').encode()); expect('Bearer token')
                oauth_count = sum(path == '/oauth/token' for path, _ in requests)
                raw.clear(); os.write(master,b'mcp-test-secret\r'); expect('Connected (1 tools)'); expect('Enter manage')
                assert sum(path == '/oauth/token' for path, _ in requests) == oauth_count
                assert 'mcp-test-secret' not in raw.decode(errors='replace')
                assert any(e['provider_id']=='mcp:extra' for e in json.loads((state/'auth.json').read_text()))
                raw.clear(); os.write(master,b'extra'); expect('extra')
                raw.clear(); os.write(master,b'\x04'); expect('again')
                raw.clear(); os.write(master,b'\x04')
                deadline=time.monotonic()+5
                while any(e['name']=='extra' for e in json.loads((state/'mcp.json').read_text())):
                    assert time.monotonic()<deadline
                    if select.select([master],[],[],0.1)[0]:
                        data=os.read(master,65536); raw.extend(data); screen.feed(data)
                expect('+ Add MCP server')
                assert not any(e['provider_id']=='mcp:extra' for e in json.loads((state/'auth.json').read_text()))
                # Empty token discovers OAuth after the initial unauthenticated 401.
                raw.clear(); os.write(master,b'\x1b[B\r'); expect('MCP · Name')
                raw.clear(); os.write(master,b'oauth-extra\r'); expect('MCP · URL')
                raw.clear(); os.write(master,(endpoint+'\r').encode()); expect('Bearer token')
                request_start = len(requests)
                raw.clear(); os.write(master,b'\r'); expect('Waiting for browser callback')
                match=re.search(rb'http://127[^\s]+/authorize\?[^\s\x1b]+',raw)
                assert match,raw.decode(errors='replace')
                query=urllib.parse.parse_qs(urllib.parse.urlsplit(match[0].decode()).query)
                callback=f"http://127.0.0.1:{callback_port}/auth/callback?code=proof-code&state={query['state'][0]}"
                deadline=time.monotonic()+10
                while True:
                    try:
                        urllib.request.urlopen(callback,timeout=2).read(); break
                    except OSError:
                        assert time.monotonic()<deadline
                        time.sleep(.05)
                expect('Connected (1 tools)'); expect('Enter manage')
                flow=requests[request_start:]
                assert any(path=='/mcp' and not body.get('authorization') for path,body in flow)
                assert any(path=='/.well-known/oauth-authorization-server' for path,_ in flow)
                assert sum(path=='/oauth/token' for path,_ in flow)==1
                registration=next(body for path,body in flow if path=='/oauth/register')
                assert registration['redirect_uris']==[f'http://127.0.0.1:{callback_port}/auth/callback']
                assert registration['scope']=='identity:mint'
                token_form=next(body for path,body in flow if path=='/oauth/token')
                assert token_form['client_id']==['dynamic-proof-client']
                assert token_form['resource']==[endpoint]
                assert any(path=='/mcp' and body.get('authorization')=='Bearer mcp-test-secret' for path,body in flow)
                assert any(e['provider_id']=='mcp:oauth-extra' and e['kind']=='oauth' for e in json.loads((state/'auth.json').read_text()))
                raw.clear(); os.write(master,b'\x1b'); expect('\x1b[?2004h'); expect('❯')
                raw.clear(); os.write(master,b'/quit\r'); expect('Goodbye.'); assert child.wait(timeout=5)==0
                assert termios.tcgetattr(slave)==attrs
                assert not screen.saw_alt_screen
            finally: stop(child); os.close(master); os.close(slave)
            code,out=run(binary,env,'mcp','remove','oauth-extra'); assert code==0,out
            code,out=run(binary,env,'mcp','remove','demo'); assert code==0,out
            assert json.loads((state/'mcp.json').read_text())==[]
            assert json.loads((state/'mcp-cache.json').read_text())==[]
            assert not any(e['provider_id']=='mcp:demo' for e in json.loads((state/'auth.json').read_text()))
            return
        if kind=='help':
            for args, inp in [(('--help',),''),(('--no-color',),'/help\n/quit\n')]:
                code,out=run(binary,env,*args,input=inp); assert code==0 and '/providers' in out and '/quit' in out, out
        elif kind=='tui_reliability':
            master, slave = pty.openpty()
            fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack('HHHH', 36, 120, 0, 0))
            original = termios.tcgetattr(slave)
            def ctty():
                os.setsid()
                fcntl.ioctl(0, termios.TIOCSCTTY, 0)
            renv = {k: v for k, v in env.items() if k != 'COLUMNS'}
            child = subprocess.Popen([binary, '--no-color'], env=renv, stdin=slave, stdout=slave, stderr=slave, preexec_fn=ctty)
            raw = bytearray(); all_raw = bytearray(); screen = Screen(36, 120)
            def drain(delay=.08):
                deadline = time.monotonic() + delay
                while time.monotonic() < deadline:
                    if select.select([master], [], [], .01)[0]:
                        data = os.read(master, 65536)
                        raw.extend(data); all_raw.extend(data); screen.feed(data)
            def prompt():
                deadline = time.monotonic() + 15
                while '❯' not in screen.text():
                    assert time.monotonic() < deadline, screen.text()
                    drain()
            def composer():
                return [''.join(row).rstrip() for row in screen.lines if ''.join(row).startswith('❯')][-1]
            def submit(expected):
                def chat_reqs():
                    return [r for r in requests if not any(m.get('role') == 'system' and 'session title' in m.get('content', '').lower() for m in r[1].get('messages', []))]
                count = len(chat_reqs())
                os.write(master, b'\r')
                deadline = time.monotonic() + 15
                while len(chat_reqs()) == count or 'E2E_FINAL_REPLY' not in raw.decode(errors='replace'):
                    assert time.monotonic() < deadline, raw.decode(errors='replace')
                    drain()
                drain(.3)
                body = chat_reqs()[-1][1]
                users = [m for m in body['messages'] if m['role'] == 'user']
                assert users[-1]['content'] == expected, users
                raw.clear()
            try:
                prompt(); drain(.2)
                os.write(master, b'draft'); drain(.2)
                os.write(master, b'\x1b'); drain(.3)
                assert composer() == '❯ draft', screen.text()
                assert 'Press Esc again to clear' in screen.text(), screen.text()
                os.write(master, b'\x1b'); drain(.3)
                assert composer() == '❯', screen.text()
                assert 'Press Esc again to clear' not in screen.text(), screen.text()
                os.write(master, b'\x1b[C\x1b[D\x1b[H\x1b[F\x1b[3~\x1b[1;5Ahi')
                drain(.3)
                assert composer() == '❯ hi', composer()
                submit('hi')
                expected = 'prefix '
                os.write(master, expected.encode()); drain(.2)
                for scalar in '世界🚀':
                    for byte in scalar.encode():
                        os.write(master, bytes([byte])); drain(.06)
                        assert composer().startswith(('❯ ' + expected).rstrip()), composer()
                    expected += scalar
                    assert composer() == '❯ ' + expected, composer()
                submit(expected)
                os.write(master, b'\x1b[200~hello\r\nworld\x1b[201~'); drain(.3)
                lines = [''.join(row).rstrip() for row in screen.lines]
                pidx = [i for i, line in enumerate(lines) if line.startswith('❯')][-1]
                assert lines[pidx] == '❯ hello' and lines[pidx + 1] == '  world', lines[pidx:pidx + 3]
                assert len([r for r in requests if not any(m.get('role') == 'system' and 'session title' in m.get('content', '').lower() for m in r[1].get('messages', []))]) == 2, requests
                submit('hello\nworld')
                # Ctrl+J (LF) inserts a newline in the composer; CR submits both lines.
                def chat_reqs_now():
                    return [r for r in requests if not any(m.get('role') == 'system' and 'session title' in m.get('content', '').lower() for m in r[1].get('messages', []))]
                count = len(chat_reqs_now())
                os.write(master, b'line1\x0aline2\r')
                deadline = time.monotonic() + 15
                while len(chat_reqs_now()) == count or 'E2E_FINAL_REPLY' not in raw.decode(errors='replace'):
                    assert time.monotonic() < deadline, raw.decode(errors='replace')
                    drain()
                drain(.3)
                users = [m for m in chat_reqs_now()[-1][1]['messages'] if m['role'] == 'user']
                assert users[-1]['content'] == 'line1\nline2', users
                raw.clear()
                # Force a same-text repaint after resizing with an ignored key.
                raw.clear()
                fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack('HHHH', 24, 80, 0, 0))
                screen = Screen(24, 80)
                os.write(master, b'\x1b[C'); prompt(); drain(.3)
                assert composer() == '❯', screen.text()
                rules = [line for line in raw.decode().splitlines() if '─' in line]
                assert rules and all(line.count('─') == 79 for line in rules), rules
                os.write(master, b'\x03'); drain(.3)
                assert child.poll() is None
                assert 'Press Ctrl+C again to exit' in screen.text(), screen.text()
                os.write(master, b'\x03'); drain(.5)
                assert child.wait(timeout=5) == 0
                drain(.1)
                assert termios.tcgetattr(slave) == original
                assert not screen.saw_alt_screen
                for seq in (b'\x1b[?25h', b'\x1b[?2004l', b'\x1b[?2026l'):
                    assert seq in raw, seq
                assert not any(seq in all_raw for seq in (b'\x1b[?1049', b'\x1b[?1047', b'\x1b[?47'))
            finally:
                stop(child); os.close(master); os.close(slave)
        elif kind=='tools':
            code,out=run(binary,env,'--session','proof','perform proof')
            assert code==0 and out.count('E2E_FINAL_REPLY')==1, out
            assert (workspace/'proof.txt').read_text()=='verified\n'
            assert (workspace/'shell-proof.txt').read_text()=='verified\n'
            messages=[json.loads(line) for line in (state/'sessions/proof.jsonl').read_text().splitlines()]
            assert [m['role'] for m in messages]==['User','Assistant','Tool','Assistant','Tool','Assistant','Tool','Assistant'], messages
            assert messages[-1]['parts']==[{'Text': {'0': 'E2E_FINAL_REPLY'}}] and len(requests)==4
        elif kind=='error':
            code,out=run(binary,env,'hello'); assert (code!=0 or 'Error:' in out) and '401' in out, out
        elif kind=='codex_responses':
            hits = []
            class RespHandler(http.server.BaseHTTPRequestHandler):
                def log_message(self, *args): pass
                def do_POST(self):
                    body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                    hits.append((self.path, self.headers.get('Authorization'), body))
                    if len(hits) == 1:
                        sse = (
                            'data: ' + json.dumps({'type': 'response.output_item.done', 'item': {'type': 'function_call', 'call_id': 'c1', 'name': 'write', 'arguments': json.dumps({'path': 'codex.txt', 'content': 'codex-ok\n'})}}) + '\n\n'
                            'data: ' + json.dumps({'type': 'response.completed', 'response': {'output': [{'type': 'function_call', 'call_id': 'c1', 'name': 'write', 'arguments': json.dumps({'path': 'codex.txt', 'content': 'codex-ok\n'})}]}}) + '\n\n'
                        ).encode()
                    else:
                        sse = (
                            'data: ' + json.dumps({'type': 'response.output_text.delta', 'delta': 'CODEX_OK'}) + '\n\n'
                            'data: ' + json.dumps({'type': 'response.completed', 'response': {'output': []}}) + '\n\n'
                        ).encode()
                    self.send_response(200); self.send_header('Content-Type', 'text/event-stream')
                    self.send_header('Content-Length', str(len(sse))); self.end_headers(); self.wfile.write(sse)
            srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), RespHandler)
            thr = threading.Thread(target=srv.serve_forever, daemon=True); thr.start()
            try:
                cenv = dict(env, BLOODBOT_BASE_URL=f'http://127.0.0.1:{srv.server_port}/backend-api/codex', BLOODBOT_API_KEY='codex-test-tok')
                code, out = run(binary, cenv, '--session', 'codex', 'run codex')
                assert code == 0 and out.count('CODEX_OK') == 1, out
                assert (workspace/'codex.txt').read_text() == 'codex-ok\n'
                assert hits[0][0] == '/backend-api/codex/responses' and hits[0][1] == 'Bearer codex-test-tok'
            finally:
                srv.shutdown(); srv.server_close(); thr.join()
        elif kind=='anthropic_messages':
            hits = []
            class AnthHandler(http.server.BaseHTTPRequestHandler):
                def log_message(self, *args): pass
                def do_POST(self):
                    body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                    hits.append((self.path, self.headers.get('x-api-key'), self.headers.get('anthropic-version'), body))
                    if len(hits) == 1:
                        msg = {'content': [{'type': 'tool_use', 'id': 'tu1', 'name': 'write', 'input': {'path': 'anth.txt', 'content': 'anth-ok\n'}}], 'stop_reason': 'tool_use'}
                    else:
                        msg = {'content': [{'type': 'text', 'text': 'ANTH_OK'}], 'stop_reason': 'end_turn'}
                    payload = json.dumps(msg).encode()
                    self.send_response(200); self.send_header('Content-Type', 'application/json')
                    self.send_header('Content-Length', str(len(payload))); self.end_headers(); self.wfile.write(payload)
            srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), AnthHandler)
            thr = threading.Thread(target=srv.serve_forever, daemon=True); thr.start()
            try:
                aenv = dict(env, BLOODBOT_BASE_URL=f'http://127.0.0.1:{srv.server_port}/v1/messages', BLOODBOT_API_KEY='anth-test-key')
                code, out = run(binary, aenv, '--session', 'anth', 'run anth')
                assert code == 0 and out.count('ANTH_OK') == 1, out
                assert (workspace/'anth.txt').read_text() == 'anth-ok\n'
                assert hits[0][0] == '/v1/messages' and hits[0][1] == 'anth-test-key' and hits[0][2] == '2023-06-01'
            finally:
                srv.shutdown(); srv.server_close(); thr.join()
        else:
            if kind=='login_wizard': env.pop('BLOODBOT_API_KEY',None)
            if kind=='slash_menu':
                demo_dir = workspace/'.agents/skills/demo-skill'
                demo_dir.mkdir(parents=True, exist_ok=True)
                (demo_dir/'SKILL.md').write_text('---\nname: demo-skill\ndescription: Demo skill for E2E\n---\nDemo body\n')
            master,slave=pty.openpty()
            def terminal_session():
                os.setsid()
                fcntl.ioctl(0, termios.TIOCSCTTY, 0)
            child=subprocess.Popen([binary,'--no-color'],env=env,stdin=slave,stdout=slave,stderr=slave,preexec_fn=terminal_session)
            pid=child.pid
            original_attrs=termios.tcgetattr(slave)
            screen=Screen(); raw=bytearray()
            def expect(needle):
                deadline=time.monotonic()+15
                while needle not in raw.decode(errors='replace'):
                    assert time.monotonic()<deadline, raw.decode(errors='replace')
                    if select.select([master],[],[],.1)[0]:
                        data=os.read(master,65536); raw.extend(data); screen.feed(data)
            try:
                expect('bloodbot')
                if kind=='sessions':
                    def command(text, expected):
                        raw.clear()
                        os.write(master, (text+'\r').encode())
                        expect(expected)
                        expect('\x1b[?2004h')
                        expect('❯')
                    def index():
                        path = state/'sessions/index.json'
                        return json.loads(path.read_text()) if path.exists() else []
                    def entries(sid):
                        return (state/'sessions'/f'{sid}.jsonl').read_bytes()
                    expect('new session'); expect('\x1b[?2004h'); expect('❯')
                    assert index()==[], index()
                    # 1. Generic greeting turn must NOT trigger a permanent LLM title.
                    title_reqs_before = [r for r in requests if any(m.get('role') == 'system' and 'session title' in m.get('content', '').lower() for m in r[1].get('messages', []))]
                    command('hii', 'E2E_FINAL_REPLY')
                    command('/status', 'Auth:')
                    saved=index(); assert len(saved)==1, saved
                    original=saved[0]['id']
                    assert saved[0]['title']=='hii', saved
                    title_reqs_after_greet = [r for r in requests if any(m.get('role') == 'system' and 'session title' in m.get('content', '').lower() for m in r[1].get('messages', []))]
                    assert len(title_reqs_after_greet) == len(title_reqs_before), title_reqs_after_greet
                    # 2. First real turn silently auto-updates index.json title without leaking to terminal.
                    raw.clear()
                    os.write(master, b'session proof first message\r')
                    expect('E2E_FINAL_REPLY')
                    expect('\x1b[?2004h')
                    expect('❯')
                    turn_out = raw.decode(errors='replace')
                    assert 'session title' not in turn_out.lower(), turn_out
                    assert 'Fix login redirect' not in turn_out, turn_out
                    after_reply = turn_out.split('E2E_FINAL_REPLY', 1)[1]
                    assert 'Thinking…' not in after_reply, after_reply
                    command('/status', 'Auth:')
                    saved=index(); assert len(saved)==1, saved
                    assert saved[0]['id']==original, saved
                    assert saved[0]['title']=='Fix login redirect', saved
                    title_reqs_after_real = [r for r in requests if any(m.get('role') == 'system' and 'session title' in m.get('content', '').lower() for m in r[1].get('messages', []))]
                    assert len(title_reqs_after_real) == len(title_reqs_before) + 1, title_reqs_after_real
                    # 3. Explicit /title Custom Name is never overwritten on subsequent turns.
                    command('/title Custom Name', 'Title: Custom Name')
                    assert next(s for s in index() if s['id']==original)['title']=='Custom Name'
                    command('another real follow-up question', 'E2E_FINAL_REPLY')
                    command('/status', 'Auth:')
                    assert next(s for s in index() if s['id']==original)['title']=='Custom Name'
                    title_reqs_after_custom = [r for r in requests if any(m.get('role') == 'system' and 'session title' in m.get('content', '').lower() for m in r[1].get('messages', []))]
                    assert len(title_reqs_after_custom) == len(title_reqs_after_real), title_reqs_after_custom
                    # Restore expected title label for the rest of the session flow assertions.
                    command('/title session proof first message', 'Title: session proof first message')
                    saved=index()
                    original_body=entries(original)
                    command('/new', 'new session')
                    assert index()==saved
                    command('/status', 'new session (unsaved draft)')
                    command('/sessions', 'Sessions · resume')
                    assert 'session proof first message' in screen.text(), screen.text()
                    command('', 'E2E_FINAL_REPLY')
                    assert 'session proof first message' in screen.text(), screen.text()
                    command('/fork', 'Forked:')
                    saved=index(); assert len(saved)==2, saved
                    fork=next(s for s in saved if s['id']!=original)
                    sid=fork['id']; assert fork['parent_id']==original, fork
                    body=entries(sid)
                    command('/undo', 'Undid turn:')
                    undone=next(s for s in index() if s['id']==sid)
                    assert undone['revert_message_id'], undone
                    assert entries(sid)==body
                    command('/redo', 'Restored to latest turn.')
                    assert next(s for s in index() if s['id']==sid)['revert_message_id']==''
                    assert entries(sid)==body
                    command('/title session proof renamed', 'Title: session proof renamed')
                    assert next(s for s in index() if s['id']==sid)['title']=='session proof renamed'
                    before=len(requests)
                    command('/compact preserve proof details', 'non-destructive checkpoint.')
                    compacted=entries(sid)
                    assert compacted.startswith(body) and len(compacted.splitlines())==len(body.splitlines())+1
                    checkpoint=json.loads(compacted.splitlines()[-1])
                    assert 'Compaction' in json.dumps(checkpoint), checkpoint
                    assert 'E2E_FINAL_REPLY' in json.dumps(checkpoint), checkpoint
                    assert len(requests)==before+1 and requests[-1][0]=='/v1/chat/completions'
                    assert 'preserve proof details' in requests[-1][1]['messages'][-1]['content']
                    command('/delete '+sid, 'Deleted session: '+sid)
                    assert [s['id'] for s in index()]==[original]
                    assert not (state/'sessions'/f'{sid}.jsonl').exists()
                    assert entries(original)==original_body
                    command('/status', 'new session (unsaved draft)')
                    command('/clear', 'new session')
                    assert len(index())==1
                    # Pipes use the formatted list rather than the interactive picker.
                    code,out=run(binary,env,'--no-color',input='/sessions\n/quit\n')
                    assert code==0 and original in out and 'session proof first message' in out, out
                    assert 'Sessions · resume' not in out, out
                    # Verify /res autocompletes /resume directly, /rename alias, clean-screen replay, and global --continue.
                    command('/new', 'new session')
                    command('UNIQUE_MARKER_A', 'E2E_FINAL_REPLY')
                    command('/rename Alpha Session', 'Title: Alpha Session')
                    command('/new', 'new session')
                    # cli_now_ms() uses second precision (date +%s); sleep >1s so Session B is strictly newest.
                    time.sleep(1.1)
                    command('UNIQUE_MARKER_B', 'E2E_FINAL_REPLY')
                    assert 'UNIQUE_MARKER_B' in screen.text(), screen.text()
                    # Verify removed aliases are NOT in '/' autocomplete.
                    for removed in ('/model', '/provider', '/session', '/skill'):
                        raw.clear()
                        os.write(master, removed.encode())
                        expect('❯ ' + removed)
                        time.sleep(0.15)
                        while select.select([master],[],[],.05)[0]:
                            data=os.read(master,65536); raw.extend(data); screen.feed(data)
                        menu_text = screen.text()
                        assert f'› {removed} ' not in menu_text and f'  {removed} ' not in menu_text, f'Removed alias {removed} still in autocomplete:\n{menu_text}'
                        os.write(master, b'\x03')
                        expect('❯')
                    # Wait briefly so Session B has a strictly newer updated_ms than Session A.
                    raw.clear()
                    os.write(master, b'/res')
                    expect('/resume')
                    assert '/resume' in screen.text(), screen.text()
                    os.write(master, b'\x03')
                    expect('❯')
                    # Inline CRUD inside /sessions picker: Ctrl+R rename, Ctrl+E archive, Ctrl+S show archived, Ctrl+D 2-press delete.
                    def wait_screen(needle, absent=None):
                        deadline = time.monotonic() + 10
                        while True:
                            if select.select([master],[],[],.05)[0]:
                                data=os.read(master,65536); raw.extend(data); screen.feed(data)
                            txt = screen.text()
                            if needle in txt and (absent is None or absent not in txt):
                                return txt
                            assert time.monotonic() < deadline, f'Timed out waiting for {needle!r} (absent={absent!r}):\n{txt}'
                    command('/sessions Alpha', 'Sessions · resume')
                    wait_screen('Alpha Session')
                    alpha_id = next(s['id'] for s in index() if s['title'] == 'Alpha Session')
                    # Ctrl+R rename inline
                    raw.clear(); os.write(master, b'\x12')
                    wait_screen('Rename session')
                    os.write(master, b' v2\r')
                    wait_screen('Sessions · resume')
                    assert next(s for s in index() if s['id'] == alpha_id)['title'] == 'Alpha Session v2', index()
                    # Clear filter query then re-open on Alpha Session v2
                    # Ctrl+E archive (hides it from picker)
                    raw.clear(); os.write(master, b'\x05')
                    wait_screen('No matching sessions')
                    assert next(s for s in index() if s['id'] == alpha_id)['archived'] is True, index()
                    # Ctrl+S reveals archived sessions again
                    raw.clear(); os.write(master, b'\x13')
                    wait_screen('incl. archived')
                    wait_screen('Alpha Session v2')
                    # Ctrl+D once asks confirmation and does NOT delete
                    raw.clear(); os.write(master, b'\x04')
                    wait_screen('Press Ctrl+D again to delete')
                    assert any(s['id'] == alpha_id for s in index()), f'1st Ctrl+D deleted session prematurely: {index()}'
                    # Any other key cancels delete confirmation
                    raw.clear(); os.write(master, b'\x1b')
                    wait_screen('Enter resume', absent='Press Ctrl+D again')
                    assert any(s['id'] == alpha_id for s in index()), index()
                    # Ctrl+D twice deletes cleanly from index.json and disk
                    raw.clear(); os.write(master, b'\x04')
                    wait_screen('Press Ctrl+D again to delete')
                    raw.clear(); os.write(master, b'\x04')
                    wait_screen('No matching sessions')
                    assert not any(s['id'] == alpha_id for s in index()), f'2nd Ctrl+D did not delete session: {index()}'
                    assert not (state/'sessions'/f'{alpha_id}.jsonl').exists()
                    # Cancel picker back to main composer
                    raw.clear(); os.write(master, b'\x1b')
                    expect('\x1b[?2004h'); expect('❯')
                    # Create a fresh Alpha session to test resume replay clearing Session B
                    command('/new', 'new session')
                    command('UNIQUE_MARKER_C', 'E2E_FINAL_REPLY')
                    command('/rename Gamma Session', 'Title: Gamma Session')
                    command('/new', 'new session')
                    time.sleep(1.1)
                    command('UNIQUE_MARKER_B', 'E2E_FINAL_REPLY')
                    command('/resume Gamma', 'Sessions · resume')
                    assert 'Gamma Session' in screen.text(), screen.text()
                    raw.clear()
                    os.write(master, b'\r')
                    expect('UNIQUE_MARKER_C')
                    expect('\x1b[?2004h')
                    expect('❯')
                    replayed_text = screen.text()
                    assert 'UNIQUE_MARKER_B' not in replayed_text, f'Old session B text leaked after resuming Gamma:\n{replayed_text}'
                    assert 'UNIQUE_MARKER_C' in replayed_text, replayed_text
                    assert 'E2E_FINAL_REPLY' in replayed_text, replayed_text
                    raw.clear(); os.write(master, b'/quit\r'); expect('Goodbye.')
                    assert child.wait(timeout=5)==0
                    assert termios.tcgetattr(slave)==original_attrs
                    assert not screen.saw_alt_screen
                    # Non-interactive CLI CRUD subcommands: list, rename, archive, unarchive, delete, error exit.
                    gamma_id = next(s['id'] for s in index() if s['title'] == 'Gamma Session')
                    code, out = run(binary, env, 'sessions', 'list')
                    assert code == 0 and gamma_id in out and 'Gamma Session' in out, (code, out)
                    code, out = run(binary, env, 'sessions', 'rename', gamma_id, 'Gamma', 'CLI', 'Title')
                    assert code == 0 and 'Gamma CLI Title' in out, (code, out)
                    assert next(s for s in index() if s['id'] == gamma_id)['title'] == 'Gamma CLI Title', index()
                    code, out = run(binary, env, 'sessions', 'archive', gamma_id)
                    assert code == 0, (code, out)
                    assert next(s for s in index() if s['id'] == gamma_id)['archived'] is True, index()
                    code, out = run(binary, env, 'sessions', 'list')
                    assert code == 0 and gamma_id not in out, (code, out)
                    code, out = run(binary, env, 'sessions', 'list', '--all')
                    assert code == 0 and gamma_id in out and 'archived' in out, (code, out)
                    code, out = run(binary, env, 'sessions', 'unarchive', gamma_id)
                    assert code == 0, (code, out)
                    code, out = run(binary, env, 'sessions', 'list')
                    assert code == 0 and gamma_id in out, (code, out)
                    code, out = run(binary, env, 'sessions', 'delete', gamma_id)
                    assert code == 0, (code, out)
                    assert not any(s['id'] == gamma_id for s in index()), index()
                    assert not (state/'sessions'/f'{gamma_id}.jsonl').exists()
                    code, out = run(binary, env, 'sessions', 'delete', '../bad')
                    assert code != 0 and 'Error:' in out, (code, out)
                    code, out = run(binary, env, 'sessions', 'rename', gamma_id)
                    assert code != 0 and 'Error:' in out, (code, out)
                    # Launch --continue from a brand-new different temp workspace directory.
                    other_ws = workspace.parent / 'other_workspace'
                    other_ws.mkdir(exist_ok=True)
                    cont_env = dict(env, BLOODBOT_WORKSPACE=str(other_ws))
                    cmaster, cslave = pty.openpty()
                    cchild = subprocess.Popen([binary, '--no-color', '--continue'], env=cont_env, stdin=cslave, stdout=cslave, stderr=cslave, preexec_fn=terminal_session)
                    cscreen = Screen(); craw = bytearray()
                    try:
                        cdeadline = time.monotonic() + 15
                        while '\x1b[?2004h' not in craw.decode(errors='replace'):
                            assert time.monotonic() < cdeadline, craw.decode(errors='replace')
                            if select.select([cmaster], [], [], .1)[0]:
                                data = os.read(cmaster, 65536); craw.extend(data); cscreen.feed(data)
                        cont_text = cscreen.text()
                        assert 'UNIQUE_MARKER_B' in cont_text, f'--continue did not replay globally most recent session B:\n{cont_text}'
                        assert 'E2E_FINAL_REPLY' in cont_text, cont_text
                        os.write(cmaster, b'/quit\r')
                        cdeadline = time.monotonic() + 10
                        while 'Goodbye.' not in craw.decode(errors='replace'):
                            assert time.monotonic() < cdeadline, craw.decode(errors='replace')
                            if select.select([cmaster], [], [], .1)[0]:
                                data = os.read(cmaster, 65536); craw.extend(data); cscreen.feed(data)
                        assert cchild.wait(timeout=5) == 0
                        assert not cscreen.saw_alt_screen
                    finally:
                        stop(cchild); os.close(cmaster); os.close(cslave)
                    return
                if kind=='visual_streaming':
                    token_gate = threading.Event()
                    gate_state = {'released': False, 'chunks_sent': 0}
                    class SlowStreamHandler(http.server.BaseHTTPRequestHandler):
                        def log_message(self, *args): pass
                        def do_POST(self):
                            body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                            self.send_response(200)
                            self.send_header('Content-Type', 'text/event-stream')
                            self.send_header('Transfer-Encoding', 'chunked')
                            self.end_headers()
                            msgs = body.get('messages', [])
                            last_role = msgs[-1]['role'] if msgs else ''
                            last_content = msgs[-1].get('content', '') if msgs else ''
                            def write_sse(chunk_str):
                                data = chunk_str.encode()
                                self.wfile.write(f'{len(data):x}\r\n'.encode() + data + b'\r\n')
                                self.wfile.flush()
                            if 'run slow tool' in last_content and last_role == 'user':
                                write_sse('data: ' + json.dumps({'choices': [{'delta': {'tool_calls': [{'index': 0, 'id': 'call_slow', 'type': 'function', 'function': {'name': 'bash', 'arguments': json.dumps({'command': 'sleep 0.6 && echo slow_tool_ok'})}}]}, 'finish_reason': 'tool_calls'}]}) + '\n\n')
                                time.sleep(0.05)
                                write_sse('data: [DONE]\n\n')
                            elif last_role == 'tool':
                                write_sse('data: ' + json.dumps({'choices': [{'delta': {'content': 'TOOL_LOOP_DONE'}, 'finish_reason': 'stop'}]}) + '\n\n')
                                time.sleep(0.05)
                                write_sse('data: [DONE]\n\n')
                            else:
                                time.sleep(0.20)
                                write_sse('data: ' + json.dumps({'choices': [{'delta': {'reasoning_content': 'checking layout'}, 'finish_reason': None}]}) + '\n\n')
                                time.sleep(0.15)
                                write_sse('data: ' + json.dumps({'choices': [{'delta': {'content': 'TOK_ALPHA '}, 'finish_reason': None}]}) + '\n\n')
                                gate_state['chunks_sent'] = 1
                                # True real-time token gate: hold Chunk 2 until the PTY reader confirms TOK_ALPHA is on-screen.
                                gate_state['released'] = token_gate.wait(timeout=5.0)
                                table_md = (
                                    "| Task | Details |\n"
                                    "|---|---|\n"
                                    "| OS | Linux |\n"
                                    "| Meeting | Review tomorrow's calendar and prepare a linked brief for each external meeting. |"
                                )
                                chunk2 = 'TOK_BETA Hello **bold** — it’s `code` 🚀\n```txt\ninside\n```\n' + table_md
                                write_sse('data: ' + json.dumps({'choices': [{'delta': {'content': chunk2}, 'finish_reason': 'stop'}]}) + '\n\n')
                                gate_state['chunks_sent'] = 2
                                time.sleep(0.05)
                                write_sse('data: [DONE]\n\n')
                            self.wfile.write(b'0\r\n\r\n'); self.wfile.flush()
                    ssrv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), SlowStreamHandler)
                    sthr = threading.Thread(target=ssrv.serve_forever, daemon=True); sthr.start()
                    try:
                        stop(child); os.close(master); os.close(slave)
                        # No COLUMNS env var — mimics a real desktop terminal!
                        venv = {k: v for k, v in env.items() if k not in ('COLUMNS', 'NO_COLOR')}
                        venv['BLOODBOT_BASE_URL'] = f'http://127.0.0.1:{ssrv.server_port}/v1'
                        master, slave = pty.openpty()
                        fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack('HHHH', 36, 120, 0, 0))
                        original_attrs = termios.tcgetattr(slave)
                        def ctty(): os.setsid(); fcntl.ioctl(slave, termios.TIOCSCTTY, 0)
                        child = subprocess.Popen([binary], env=venv, stdin=slave, stdout=slave, stderr=slave, preexec_fn=ctty)
                        screen = Screen(36, 120); raw = bytearray()
                        expect('❯')
                        raw.clear()
                        os.write(master, b'show markdown\r')
                        expect('checking layout')
                        assert '❯' in screen.text(), screen.text()
                        assert screen.text().count('─') >= 238, screen.text()
                        # Blinking cursor MUST stay parked on the ❯ prompt line, NOT below the bottom rule!
                        prompt_rows = [i for i, row in enumerate(screen.lines) if ''.join(row).startswith('❯')]
                        assert prompt_rows and screen.row == prompt_rows[-1] and screen.col == 2, (screen.row, screen.col, prompt_rows, screen.text())
                        # Live typing mid-stream MUST appear inside the composer while streaming!
                        os.write(master, b'follow up')
                        deadline = time.monotonic() + 5
                        while '❯ follow up' not in screen.text():
                            assert time.monotonic() < deadline, screen.text()
                            if select.select([master], [], [], 0.05)[0]:
                                data = os.read(master, 65536); raw.extend(data); screen.feed(data)
                        mid_stream_rows = [i for i, row in enumerate(screen.lines) if ''.join(row).startswith('❯ follow up')]
                        assert mid_stream_rows and screen.row == mid_stream_rows[-1] and screen.col == 2 + len('follow up'), (screen.row, screen.col, mid_stream_rows, screen.text())
                        # Wait until TOK_ALPHA reaches the live terminal screen BEFORE releasing Chunk 2!
                        alpha_deadline = time.monotonic() + 5
                        while 'TOK_ALPHA' not in screen.text():
                            assert time.monotonic() < alpha_deadline, f'TOK_ALPHA never appeared live before gate!\n{screen.text()}'
                            if select.select([master], [], [], 0.05)[0]:
                                data = os.read(master, 65536); raw.extend(data); screen.feed(data)
                        assert 'TOK_BETA' not in screen.text(), f'TOK_BETA appeared before token gate was released!\n{screen.text()}'
                        assert gate_state['chunks_sent'] == 1, gate_state
                        token_gate.set()
                        expect('inside')
                        expect('\x1b[?2004h')
                        time.sleep(0.15)
                        while select.select([master], [], [], 0.05)[0]:
                            data = os.read(master, 65536); raw.extend(data); screen.feed(data)
                        stream_raw = raw.decode(errors='replace')
                        rendered = screen.text()
                        assert gate_state['released'], 'token_gate timed out before PTY released Chunk 2'
                        assert rendered.count('TOK_ALPHA') == 1, rendered
                        assert 'TOK_BETA' in rendered, rendered
                        # Draft typed mid-stream MUST survive into the post-stream composer!
                        post_prompt_rows = [i for i, row in enumerate(screen.lines) if ''.join(row).startswith('❯ follow up')]
                        assert post_prompt_rows, rendered
                        assert 'python3' not in (Path(__file__).resolve().parents[2] / 'src' / 'net' / 'http.blood').read_text(), 'python3 still present in src/net/http.blood'
                        assert any(g in stream_raw for g in ('·', '✢', '✳', '✶', '✻', '✽')), stream_raw
                        assert '∴ Thought for' in stream_raw, stream_raw
                        # Synchronized output & cursor hide/show wrap every live frame!
                        assert '\x1b[?2026h' in stream_raw and '\x1b[?2026l' in stream_raw, stream_raw
                        assert '\x1b[?25l' in stream_raw and '\x1b[?25h' in stream_raw, stream_raw
                        for line in stream_raw.splitlines():
                            if 'Thinking… (' in line:
                                assert not any(token in line for token in ('###', '|---|', '**bold**')), line
                        assert all(x in rendered for x in ('┌', '│', '└', 'OS', 'Linux')), rendered
                        assert '|---|' not in rendered, rendered
                        # Every rendered Markdown table border/row line on the 120-col screen must have exact matching width < 120.
                        # Exclude the fenced code block gutter line ('│ inside').
                        table_lines = [
                            line for line in rendered.splitlines()
                            if any(ch in line for ch in ('┌', '│', '├', '└')) and line.strip() != '│ inside'
                        ]
                        assert len(table_lines) >= 6, list(enumerate(table_lines))
                        table_widths = [len(line) for line in table_lines]
                        assert all(w < 120 for w in table_widths) and len(set(table_widths)) == 1, list(zip(table_widths, table_lines))
                        assert 'linked brief for each external meeting.' in rendered, rendered
                        # 1. User band uses neutral gray (#2a2a2a) and spans >= 110 visible cols (NOT stuck at 80!)
                        assert '\x1b[48;2;42;42;42m' in stream_raw, stream_raw
                        band_match = re.search(r'\x1b\[48;2;42;42;42m(.*?show markdown.*?)\x1b\[0m', stream_raw)
                        assert band_match, stream_raw
                        band_visible = re.sub(r'\x1b\[[0-9;]*m', '', band_match.group(1))
                        assert len(band_visible) >= 110, (len(band_visible), band_visible)
                        # 2. Markdown actually rendered (no literal **bold** or `code`!)
                        assert 'bold' in rendered and '**bold**' not in rendered, rendered
                        assert 'code' in rendered and '`code`' not in rendered, rendered
                        assert 'inside' in rendered and '```' not in rendered, rendered
                        # 3. Real ticking timer advanced beyond 0.0s!
                        timers = set(re.findall(r'\((\d+\.\d+)s\)', stream_raw))
                        assert any(t != '0.0' for t in timers), timers
                        # 3b. ADR-001 row-diff proof: pure spinner-tick frames emit ZERO hairline bytes!
                        sync_frames = re.findall(r'\x1b\[\?2026h\x1b\[\?25l(.*?)\x1b\[\?25h\x1b\[\?2026l', stream_raw, re.S)
                        tick_frames = [
                            f for f in sync_frames
                            if re.search(r'\((?!0\.0s)\d+\.\d+s\)', f)
                            and not any(tok in f for tok in ('show markdown', 'checking layout', 'TOK_ALPHA', 'TOK_BETA', 'Thought for', 'follow up'))
                        ]
                        assert tick_frames, f'no pure spinner-tick frames found in {len(sync_frames)} sync frames'
                        for tf in tick_frames:
                            assert ('─' * 20) not in tf, f'spinner-tick frame redrew hairline rule: {tf!r}'
                        # Clear the preserved mid-stream draft before sending the slow tool turn.
                        os.write(master, b'\x1b\x1b')
                        time.sleep(0.15)
                        # 4. Slow synchronous tool keeps composer visible mid-execution & renders clean row!
                        raw.clear()
                        os.write(master, b'run slow tool\r')
                        expect('sleep 0.6 && echo slow_tool_ok')
                        time.sleep(0.15)
                        while select.select([master], [], [], 0.05)[0]:
                            data = os.read(master, 65536); raw.extend(data); screen.feed(data)
                        mid_tool = screen.text()
                        assert 'Bash(sleep 0.6 && echo slow_tool_ok)' in mid_tool, mid_tool
                        assert '❯' in mid_tool and mid_tool.count('─') >= 238, mid_tool
                        expect('TOOL_LOOP_DONE')
                        while select.select([master], [], [], 0.05)[0]:
                            data = os.read(master, 65536); raw.extend(data); screen.feed(data)
                        tool_rendered = screen.text()
                        assert '1 line' in tool_rendered and '1 lines' not in tool_rendered, tool_rendered
                        assert 'exit 0' not in tool_rendered, tool_rendered
                        assert 'ok bash:' not in tool_rendered, tool_rendered
                        # 5. Composer returned cleanly, no old select_bg on colored slash menu, & zero alt-screen!
                        assert not screen.saw_alt_screen
                        raw.clear()
                        os.write(master, b'/')
                        expect('/help')
                        assert b'\x1b[48;2;46;21;26m' not in raw, raw.decode(errors='replace')
                        os.write(master, b'\x03/quit\r'); expect('Goodbye.')
                        assert child.wait(timeout=5) == 0
                        assert termios.tcgetattr(slave) == original_attrs
                        return
                    finally:
                        token_gate.set()
                        ssrv.shutdown(); ssrv.server_close(); sthr.join()
                if kind=='codex_oauth':
                    import socket, urllib.parse
                    with socket.socket() as sock:
                        sock.bind(('127.0.0.1', 0)); cb_port = sock.getsockname()[1]
                    token_hits = []
                    class TokenHandler(http.server.BaseHTTPRequestHandler):
                        def log_message(self, *args): pass
                        def do_POST(self):
                            body = self.rfile.read(int(self.headers.get('Content-Length', '0'))).decode()
                            token_hits.append((self.path, body))
                            payload = json.dumps({'access_token': 'fake-codex-access', 'refresh_token': 'fake-codex-refresh', 'expires_in': 3600}).encode()
                            self.send_response(200); self.send_header('Content-Type', 'application/json')
                            self.send_header('Content-Length', str(len(payload))); self.end_headers(); self.wfile.write(payload)
                    tok_srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), TokenHandler)
                    tok_thr = threading.Thread(target=tok_srv.serve_forever, daemon=True); tok_thr.start()
                    try:
                        stop(child); os.close(master); os.close(slave)
                        oenv = dict(env, BLOODBOT_CODEX_AUTH_URL='http://127.0.0.1:9/authorize',
                                    BLOODBOT_CODEX_TOKEN_URL=f'http://127.0.0.1:{tok_srv.server_port}/oauth/token',
                                    BLOODBOT_CODEX_PORT=str(cb_port), BLOODBOT_NO_BROWSER='1')
                        master, slave = pty.openpty()
                        original_attrs = termios.tcgetattr(slave)
                        child = subprocess.Popen([binary, '--no-color'], env=oenv, stdin=slave, stdout=slave, stderr=slave, preexec_fn=terminal_session)
                        screen = Screen(); raw = bytearray()
                        expect('\x1b[?2004h'); expect('❯')
                        os.write(master, b'/login openai-codex\r')
                        expect('Waiting for browser callback')
                        text = raw.decode(errors='replace')
                        assert 'YOUR_' not in text, text
                        m = re.search(r'(http://127\.0\.0\.1:9/authorize\?\S+)', text)
                        assert m, text
                        auth_url = m.group(1)
                        q = urllib.parse.parse_qs(urllib.parse.urlsplit(auth_url).query)
                        assert q.get('code_challenge') and q.get('state'), q
                        state_val = q['state'][0]
                        cb_url = f'http://127.0.0.1:{cb_port}/auth/callback?code=fake-code&state={urllib.parse.quote(state_val, safe="")}'
                        deadline = time.monotonic() + 5
                        while True:
                            try:
                                resp = urllib.request.urlopen(cb_url, timeout=3)
                                html = resp.read().decode()
                                assert resp.status == 200 and 'Signed in to bloodbot' in html, html
                                break
                            except OSError:
                                assert time.monotonic() < deadline, 'callback listener never became ready'
                                time.sleep(0.05)
                        expect('Choose model')
                        raw.clear()
                        os.write(master, b'\n')
                        expect('Connected: openai-codex /')
                        assert stat.S_IMODE((state/'auth.json').stat().st_mode) == 0o600
                        entries = json.loads((state/'auth.json').read_text())
                        assert any(e['provider_id'] == 'openai-codex' and e['kind'] == 'oauth' and e['access_token'] == 'fake-codex-access' for e in entries), entries
                        assert token_hits and 'code=fake-code' in token_hits[0][1] and 'code_verifier=' in token_hits[0][1], token_hits
                        expect('\x1b[?2004h'); expect('❯')
                        os.write(master, b'/quit\r'); expect('Goodbye.')
                        assert child.wait(timeout=5) == 0
                        assert termios.tcgetattr(slave) == original_attrs
                        assert not screen.saw_alt_screen
                        return
                    finally:
                        tok_srv.shutdown(); tok_srv.server_close(); tok_thr.join()
                if kind=='slash_menu':
                    def visible(needle, absent=None):
                        deadline=time.monotonic()+5
                        while True:
                            if select.select([master],[],[],.05)[0]:
                                data=os.read(master,65536); raw.extend(data); screen.feed(data)
                            text=screen.text()
                            if needle in text and (absent is None or absent not in text): return text
                            assert time.monotonic()<deadline, text
                    def assert_cursor_on(prefix):
                        deadline=time.monotonic()+5
                        while True:
                            rows=[i for i,r in enumerate(screen.lines) if ''.join(r).startswith(prefix)]
                            if rows and screen.row==rows[-1] and screen.col==len(prefix): return
                            assert time.monotonic()<deadline, (prefix, screen.row, screen.col, screen.text())
                            if select.select([master],[],[],.05)[0]:
                                data=os.read(master,65536); raw.extend(data); screen.feed(data)
                    visible('❯')
                    assert_cursor_on('❯ ')
                    os.write(master,b'/')
                    visible('/help'); visible('/login'); visible('/models')
                    assert_cursor_on('❯ /')
                    os.write(master,b'demo')
                    visible('/demo-skill')
                    visible('Demo skill for E2E')
                    assert b'\x1b[48;2;46;21;26m' not in raw, raw.decode(errors='replace')
                    os.write(master,b'\x03/')
                    visible('/help')
                    os.write(master,b'mo')
                    visible('❯ /mo', '/login')
                    assert_cursor_on('❯ /mo')
                    os.write(master,b'\x1b[B\x1b[A')
                    visible('› /models ')
                    assert_cursor_on('❯ /mo')
                    os.write(master,b'\t')
                    visible('❯ /models')
                    assert_cursor_on('❯ /models ')
                    os.write(master,b'\x1b\x1b/')
                    visible('/help')
                    os.write(master,b'\x1b')
                    visible('❯ /', '/help')
                    os.write(master,b'\x1b\x1b/quit\r')
                    expect('Goodbye.')
                    assert child.wait(timeout=5)==0
                    assert termios.tcgetattr(slave)==original_attrs
                    assert not screen.saw_alt_screen
                    return
                if kind=='login_wizard':
                    expect('\x1b[?2004h'); expect('❯')
                    for command, expected in [('/login','OpenRouter'),('custom','Base URL'),(url,'API key'),('wiz-secret-999','server-dynamic-model-1'),('','Provider ID'),('','Connected:'),('hello wizard','E2E_FINAL_REPLY')]:
                        raw.clear()
                        if command=='wiz-secret-999':
                            os.write(master,command.encode())
                            expect('•'*len(command))
                            assert 'wiz-secret-999' not in raw.decode(errors='replace')
                            rows=[i for i,r in enumerate(screen.lines) if ''.join(r).startswith('❯ ')]
                            assert rows and screen.row==rows[-1] and screen.col==2+len(command), screen.text()
                            os.write(master,b'\n')
                        else: os.write(master,(command+'\r').encode())
                        expect(expected)
                        assert 'wiz-secret-999' not in raw.decode(errors='replace')
                        assert '1. OpenRouter' not in raw.decode(errors='replace')
                        if command=='wiz-secret-999':
                            expect('(live)'); assert 'wiz-secret-999' not in raw.decode(errors='replace')
                        expect('\x1b[?2004h')
                    saved_custom = json.loads((state/'providers.json').read_text())
                    assert len(saved_custom) == 1 and saved_custom[0]['id'].startswith('custom-'), saved_custom
                    assert saved_custom[0]['base_url'] == url and saved_custom[0]['default_model'] == 'server-dynamic-model-1', saved_custom
                    assert 'custom:' + saved_custom[0]['id'] in (state/'auth.json').read_text()
                    assert '1. OpenRouter' not in raw.decode(errors='replace')
                    assert stat.S_IMODE((state/'auth.json').stat().st_mode)==0o600
                    assert 'wiz-secret-999' in (state/'auth.json').read_text()
                    assert any(path=='/v1/models' and body['authorization']=='Bearer wiz-secret-999' for path,body in requests)
                    assert any(path=='/v1/chat/completions' and body['authorization']=='Bearer wiz-secret-999' and body['model']=='server-dynamic-model-1' for path,body in requests)
                    # A fresh process resolves persisted custom identity and credentials.
                    restart_env = dict(env)
                    restart_env.pop('BLOODBOT_BASE_URL', None)
                    code, out = run(binary, restart_env, input='/status\n/models\n/quit\n')
                    assert code == 0 and 'custom:' + saved_custom[0]['id'] in out and 'server-dynamic-model-1' in out, out
                    assert json.loads((state/'provider.json').read_text())['provider_id'] == 'custom:' + saved_custom[0]['id']
                    raw.clear(); os.write(master,b'/providers\r'); expect('OpenRouter')
                    os.write(master, saved_custom[0]['id'].encode() + b'\r'); expect('Provider: custom:')
                    # The /providers entry also supports no key and a manual model fallback.
                    empty_url = url.removesuffix('/v1') + '/empty'
                    for command, expected in [('/providers', 'OpenRouter'), ('Add custom', 'Base URL'), (empty_url, 'API key'), ('', 'Type a model id'), ('manual-model', 'Provider ID'), ('\x03local-manual', 'Connected: custom:local-manual')]:
                        raw.clear(); os.write(master, (command+'\r').encode()); expect(expected)
                    custom_items = json.loads((state/'providers.json').read_text())
                    assert len(custom_items) == 2 and custom_items[1]['default_model'] == 'manual-model', custom_items
                    assert 'custom:local-manual' not in (state/'auth.json').read_text()
                    assert any(path == '/empty/models' and not body['authorization'] for path, body in requests)
                    os.write(master,b'/quit\r'); expect('Goodbye.'); assert child.wait(timeout=5)==0
                    assert termios.tcgetattr(slave)==original_attrs
                    assert not screen.saw_alt_screen
                    return
                # Prompt against the isolated endpoint before switching to curated Ollama.
                expect('\x1b[?2004h'); expect('❯')
                for command, expected in [('hello','E2E_FINAL_REPLY'),('/help','show commands'),('/providers','OpenRouter'),('/models\r','Model:'),('/status','Auth:'),('/new','new session')]:
                    raw.clear(); os.write(master,(command+'\r').encode()); expect(expected)
                    if command == '/providers':
                        # Filtering the real provider picker must reveal one unified OpenAI row.
                        raw.clear(); os.write(master, b'OpenAI'); expect('OpenAI')
                        deadline = time.time() + 0.3
                        while time.time() < deadline:
                            if select.select([master],[],[],.05)[0]:
                                data=os.read(master,65536); raw.extend(data); screen.feed(data)
                        assert 'openai-codex' not in screen.text(), screen.text()
                        os.write(master, b'\r'); expect('ChatGPT / Codex OAuth'); expect('OpenAI API key')
                        assert 'Grok API key' not in screen.text(), screen.text()
                        raw.clear(); os.write(master, b'\x1b'); expect('\x1b[?2004h')
                    if command == 'hello':
                        assert '❯ hello' in screen.text() or '> hello' in screen.text(), screen.text()
                    if command.startswith('/login'): expect('https://auth.openai.com/')
                    expect('\x1b[?2004h'); expect('❯')
                raw.clear(); os.write(master,b'/clear\r'); expect('bloodbot')
                expect('\x1b[?2004h'); expect('❯')
                os.write(master,b'/quit\r'); expect('Goodbye.'); assert child.wait(timeout=5)==0
                assert not screen.saw_alt_screen
            finally: stop(child); os.close(master); os.close(slave)


def memory_loop(binary):
    hits = []
    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args): pass
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            hits.append(body)
            msgs = body.get('messages', [])
            is_title_req = any(m.get('role') == 'system' and 'session title' in m.get('content', '').lower() for m in msgs)
            if is_title_req:
                msg = {'role': 'assistant', 'content': 'Memory loop'}
            else:
                tool_count = sum(1 for m in msgs if m.get('role') == 'tool')
                user_text = ' '.join(m.get('content', '') for m in msgs if m.get('role') == 'user')
                if 'session-one' in user_text:
                    if tool_count == 0:
                        msg = {'role': 'assistant', 'content': None, 'tool_calls': [
                            {'id': 'm1', 'type': 'function', 'function': {'name': 'memory', 'arguments': json.dumps({'target': 'user', 'action': 'add', 'content': 'Prefers terse diffs'})}},
                            {'id': 'm2', 'type': 'function', 'function': {'name': 'memory', 'arguments': json.dumps({'target': 'memory', 'action': 'add', 'content': 'Run blood check after edits'})}},
                            {'id': 's1', 'type': 'function', 'function': {'name': 'skill_patch', 'arguments': json.dumps({'name': 'deploy', 'old_text': 'old step', 'new_text': 'new step'})}},
                        ]}
                    else:
                        msg = {'role': 'assistant', 'content': 'MEMORY_SAVED'}
                else:
                    msg = {'role': 'assistant', 'content': 'SESSION_TWO_OK'}
            payload = json.dumps({'choices': [{'message': msg, 'finish_reason': 'stop'}]}).encode()
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    thr = threading.Thread(target=srv.serve_forever, daemon=True)
    thr.start()
    url = f'http://127.0.0.1:{srv.server_port}/v1'
    try:
        with sandbox(url) as (env, workspace, state):
            skill_dir = state / 'skills' / 'deploy'
            skill_dir.mkdir(parents=True)
            skill_file = skill_dir / 'SKILL.md'
            skill_file.write_text('---\nname: "deploy"\ndescription: "Deploy guide"\n---\nRun old step now.\n')

            # Session 1: invoke memory (add user + memory) and skill_patch
            code, out = run(binary, env, '--session', 'mem-s1', 'session-one')
            assert code == 0 and 'MEMORY_SAVED' in out, out
            user_md = state / 'USER.md'
            memory_md = state / 'MEMORY.md'
            assert user_md.exists(), 'USER.md not created'
            assert memory_md.exists(), 'MEMORY.md not created'
            assert 'Prefers terse diffs' in user_md.read_text(), user_md.read_text()
            assert 'Run blood check after edits' in memory_md.read_text(), memory_md.read_text()
            patched_skill = skill_file.read_text()
            assert 'Run new step now.' in patched_skill and 'old step' not in patched_skill, patched_skill

            # Verify Session 1 registered both new tools, includes the Persistent Memory policy
            # even when USER.md/MEMORY.md do not exist yet, and keeps the snapshot frozen.
            s1_reqs = [h for h in hits if any('session-one' in str(m.get('content', '')) for m in h.get('messages', []))]
            assert len(s1_reqs) == 2, s1_reqs
            tool_names = {t.get('function', {}).get('name') for t in s1_reqs[0].get('tools', [])}
            assert 'memory' in tool_names and 'skill_patch' in tool_names, tool_names
            for req in s1_reqs:
                sys_prompt = next((m.get('content', '') for m in req.get('messages', []) if m.get('role') == 'system'), '')
                assert 'Persistent Memory' in sys_prompt and 'USER.md' in sys_prompt and 'MEMORY.md' in sys_prompt, sys_prompt
                assert '(empty)' in sys_prompt and 'skill_save' in sys_prompt, sys_prompt
                assert 'Prefers terse diffs' not in sys_prompt and 'Run blood check after edits' not in sys_prompt, sys_prompt

            # Session 2: new session receives frozen snapshot from USER.md and MEMORY.md
            code, out = run(binary, env, '--session', 'mem-s2', 'session-two')
            assert code == 0 and 'SESSION_TWO_OK' in out, out
            s2_reqs = [h for h in hits if any('session-two' in str(m.get('content', '')) for m in h.get('messages', []))]
            assert len(s2_reqs) == 1, s2_reqs
            s2_sys = next((m.get('content', '') for m in s2_reqs[0].get('messages', []) if m.get('role') == 'system'), '')
            assert 'USER.md' in s2_sys and 'Prefers terse diffs' in s2_sys, s2_sys
            assert 'MEMORY.md' in s2_sys and 'Run blood check after edits' in s2_sys, s2_sys

            # /memory with no args displays both files and their char budgets
            code, out = run(binary, env, input='/memory\n/quit\n')
            assert code == 0, out
            assert 'USER.md (' in out and '/1375 chars)' in out, out
            assert 'Prefers terse diffs' in out, out
            assert 'MEMORY.md (' in out and '/2200 chars)' in out, out
            assert 'Run blood check after edits' in out, out
    finally:
        srv.shutdown()
        srv.server_close()
        thr.join()


def plugins_tui(binary):
    with server() as (url, _), sandbox(url) as (env, workspace, state):
        bad_dir = state / 'plugins' / 'broken-plugin'
        bad_dir.mkdir(parents=True)
        (bad_dir / 'plugin.json').write_text('{not valid json')
        master, slave = pty.openpty()
        fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack('HHHH', 36, 120, 0, 0))
        original_attrs = termios.tcgetattr(slave)
        def terminal_session():
            os.setsid()
            fcntl.ioctl(0, termios.TIOCSCTTY, 0)
        child = subprocess.Popen([binary, '--no-color'], env=env, stdin=slave, stdout=slave, stderr=slave, preexec_fn=terminal_session)
        screen = Screen(36, 120)
        raw = bytearray()
        all_raw = bytearray()
        def wait_screen(needle, absent=None):
            deadline = time.monotonic() + 10
            while True:
                if select.select([master], [], [], 0.05)[0]:
                    data = os.read(master, 65536)
                    raw.extend(data)
                    all_raw.extend(data)
                    screen.feed(data)
                txt = screen.text()
                if needle in txt and (absent is None or absent not in txt):
                    return txt
                assert time.monotonic() < deadline, f'Timed out waiting for {needle!r} (absent={absent!r}):\n{txt}'
        def expect_raw(needle):
            deadline = time.monotonic() + 10
            while needle not in raw.decode(errors='replace'):
                assert time.monotonic() < deadline, (needle, raw.decode(errors='replace'))
                if select.select([master], [], [], 0.05)[0]:
                    data = os.read(master, 65536)
                    raw.extend(data)
                    all_raw.extend(data)
                    screen.feed(data)
        try:
            wait_screen('❯')
            # 1. Open /plugins and cycle across Discover, Installed, Errors, Marketplaces with Tab / Right / Left.
            raw.clear()
            os.write(master, b'/plugins\r')
            txt = wait_screen('[Discover')
            assert 'Errors (1)' in txt, txt
            raw.clear()
            os.write(master, b'\t')
            wait_screen('[Installed]')
            raw.clear()
            os.write(master, b'\x1b[C')
            err_txt = wait_screen('[Errors (1)]')
            assert 'user:broken-plugin' in err_txt, err_txt
            assert 'Invalid plugin.json manifest' in err_txt, err_txt
            raw.clear()
            os.write(master, b'\t')
            mkt_txt = wait_screen('[Marketplaces]')
            assert 'bundled' in mkt_txt, mkt_txt
            raw.clear()
            os.write(master, b'\x1b[D')
            err_back = wait_screen('[Errors (1)]')
            assert 'user:broken-plugin' in err_back, err_back
            # Exit with Esc back to main prompt.
            raw.clear()
            os.write(master, b'\x1b')
            expect_raw('\x1b[?2004h')
            wait_screen('❯', absent='[Errors (1)]')
            # 2. Open /plugins errors directly and exit with Ctrl+C back to main prompt.
            raw.clear()
            os.write(master, b'/plugins errors\r')
            direct_txt = wait_screen('[Errors (1)]')
            assert 'user:broken-plugin' in direct_txt, direct_txt
            assert 'Invalid plugin.json manifest' in direct_txt, direct_txt
            raw.clear()
            os.write(master, b'\x03')
            expect_raw('\x1b[?2004h')
            wait_screen('❯', absent='[Errors (1)]')
            # Cleanly quit and assert terminal restoration and ADR-001 (no alt-screen).
            raw.clear()
            os.write(master, b'/quit\r')
            expect_raw('Goodbye.')
            assert child.wait(timeout=5) == 0
            assert termios.tcgetattr(slave) == original_attrs
            assert not screen.saw_alt_screen
            assert not any(seq in all_raw for seq in (b'\x1b[?1049', b'\x1b[?1047', b'\x1b[?47'))
        finally:
            stop(child)
            os.close(master)
            os.close(slave)


def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--self-test',action='store_true'); parser.add_argument('--binary',default='build/bloodbot'); args=parser.parse_args()
    tests=[('terminal screen',self_screen),('HTTP stand-in',self_http)] if args.self_test else [(name,lambda name=name:scenario(str(Path(args.binary).resolve()),name)) for name in ('help','tools','error','codex_responses','anthropic_messages','pty','sessions','login_wizard','slash_menu','codex_oauth','visual_streaming','tui_reliability','mcp')]
    if not args.self_test:
        tests.append(('web_tools',lambda:web_tools(str(Path(args.binary).resolve()))))
        tests.append(('memory_loop',lambda:memory_loop(str(Path(args.binary).resolve()))))
        tests.append(('plugins_tui',lambda:plugins_tui(str(Path(args.binary).resolve()))))
    failures=0
    for name, test in tests:
        try: test(); print('PASS:',name)
        except Exception as exc: failures+=1; print('FAIL:',name,repr(exc))
    print(f'{len(tests)-failures}/{len(tests)} scenarios passed')
    return bool(failures)

if __name__=='__main__': raise SystemExit(main())
