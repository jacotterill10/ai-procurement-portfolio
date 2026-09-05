import argparse,json,secrets,sqlite3,html
from pathlib import Path
from http.server import HTTPServer,BaseHTTPRequestHandler
from urllib.parse import urlparse
import assessment as a
import model
ROOT=Path(__file__).resolve().parent; TOKEN=secrets.token_urlsafe(32)
def db():
    (ROOT/'data').mkdir(exist_ok=True);c=sqlite3.connect(ROOT/'data/procurement.db');c.execute('CREATE TABLE IF NOT EXISTS assessments(id INTEGER PRIMARY KEY,payload TEXT NOT NULL)');return c
def load(id):
    with db() as c:row=c.execute('SELECT payload FROM assessments WHERE id=?',(id,)).fetchone()
    if not row:raise ValueError('Assessment not found.')
    return json.loads(row[0])
def save(r,id=None):
    with db() as c:
        if id is None:id=c.execute('INSERT INTO assessments(payload) VALUES(?)',(json.dumps(r),)).lastrowid
        else:c.execute('UPDATE assessments SET payload=? WHERE id=?',(json.dumps(r),id))
    return {'id':id,**r}
def report(r):
    e=lambda x:html.escape(str(x))
    return '<!doctype html><meta charset="utf-8"><title>AI procurement assessment</title><style>body{font:16px/1.6 system-ui;max-width:1000px;margin:40px auto;padding:20px}article{border-top:1px solid #bbb;padding:16px 0}pre{white-space:pre-wrap;overflow-wrap:anywhere}blockquote{border-left:3px solid #bbb;padding-left:15px}</style><h1>'+e(r['pack']['intake']['product'])+'</h1><p>Mode: '+e(r['mode'])+' · '+e(r['created'])+'</p><p>Draft assurance evidence. Decisions are locally recorded reviewer statements, not an organisational approval or legal opinion.</p><h2>Intended use</h2><pre>'+e(json.dumps(r['pack']['intake'],indent=2))+'</pre>'+''.join('<article><h2>'+e(f['requirement_id'])+' · '+e(f['status'])+'</h2><p>'+e(f['rationale'])+'</p>'+''.join('<blockquote>'+e(x['quote'])+' — '+e(x['document_id'])+'</blockquote>' for x in f['evidence'])+'<p>Follow-up: '+e(f['question'])+'</p><p>Condition: '+e(f['condition'])+'</p><pre>Reviews: '+e(json.dumps(r['reviews'].get(f['requirement_id'],[]),indent=2))+'</pre></article>' for f in r['findings'])+'<h2>Decision history</h2><pre>'+e(json.dumps(r['decisions'],indent=2))+'</pre><p>Pack SHA-256: '+e(r['pack_sha256'])+'</p><p>Exact quotation matching does not verify semantic support. Regulatory sources are screening references, not an exhaustive or automatically updated legal register. Export JSON for source text and requirement versions.</p>'
class Handler(BaseHTTPRequestHandler):
    def send(self,status,body,kind='application/json'):
        body=json.dumps(body).encode() if kind=='application/json' else body.encode() if isinstance(body,str) else body
        self.send_response(status)
        for k,v in {'Content-Type':kind+'; charset=utf-8','Content-Length':str(len(body)),'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Content-Security-Policy':"default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'"}.items():self.send_header(k,v)
        self.end_headers();self.wfile.write(body)
    def host(self):return self.headers.get('Host') in (f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}')
    def do_GET(self):
        if not self.host():return self.send(403,{'error':'Invalid host.'})
        p=urlparse(self.path).path
        try:
            if p=='/api/config':return self.send(200,{'token':TOKEN,'seed':a.SEED,'model_ready':model.configured()})
            if p=='/api/history':
                with db() as c:rows=c.execute('SELECT id,payload FROM assessments ORDER BY id DESC LIMIT 100').fetchall()
                return self.send(200,[{'id':id,'product':r['pack']['intake']['product'],'created':r['created'],'mode':r['mode']} for id,payload in rows for r in [json.loads(payload)]])
            if p.startswith('/api/assessment/'):
                parts=p.split('/');id=int(parts[3]);r=load(id)
                return self.send(200,report(r),'text/html') if len(parts)==5 and parts[4]=='report' else self.send(200,{'id':id,**r})
            files={'/':('index.html','text/html'),'/app.js':('app.js','text/javascript'),'/style.css':('style.css','text/css')}
            if p in files:
                name,kind=files[p];return self.send(200,(ROOT/'dist'/name).read_bytes(),kind)
            return self.send(404,{'error':'Not found.'})
        except (ValueError,IndexError):return self.send(404,{'error':'Not found.'})
    def do_POST(self):
        if not self.host() or self.headers.get('X-Token')!=TOKEN:return self.send(403,{'error':'Reload to renew the local request token.'})
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=500000:raise ValueError('Request must be under 500 KB.')
            data=json.loads(self.rfile.read(n))
            if not isinstance(data,dict):raise ValueError('Expected JSON object.')
            if self.path=='/api/prompt':return self.send(200,{'prompt':a.prompt(a.validate(data['pack']))})
            if self.path=='/api/assess':
                pack=a.validate(data['pack']);mode=data['mode'];name=''
                if mode=='readiness':findings=a.baseline(pack)
                elif mode=='import':findings=a.validate_findings(pack,data['analysis']);name='User-imported model output; provenance unverified'
                elif mode=='api':
                    if data.get('consent') is not True:raise ValueError('Confirm sending this pack to OpenAI before running the API assessment.')
                    findings,name=model.analyse(pack)
                else:raise ValueError('Unknown assessment mode.')
                return self.send(201,save(a.result(pack,mode,findings,name)))
            if self.path in ('/api/review','/api/decision'):
                id=int(data['id']);r=load(id)
                r=a.review(r,data['review']) if self.path=='/api/review' else a.decision(r,data['decision'])
                return self.send(200,save(r,id))
            return self.send(404,{'error':'Not found.'})
        except (ValueError,TypeError,KeyError,AttributeError) as e:return self.send(400,{'error':str(e)})
    def log_message(self,*args):pass
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8766);args=p.parse_args();server=HTTPServer(('127.0.0.1',args.port),Handler)
    print(f'AI procurement workbench: http://127.0.0.1:{args.port}\nCtrl+C to stop. No external calls unless you explicitly run the API mode.',flush=True)
    try:server.serve_forever()
    except KeyboardInterrupt:server.server_close()
