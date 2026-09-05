"""Optional OpenAI Responses adapter. No call without explicit UI confirmation."""
import os, json, urllib.request, urllib.error
from assessment import INSTRUCTIONS, digest, validate_findings

def configured():return bool(os.environ.get('OPENAI_API_KEY') and os.environ.get('PROCUREMENT_MODEL'))
def analyse(pack):
    if not configured():raise ValueError('Set OPENAI_API_KEY and PROCUREMENT_MODEL in the server environment, or use the chat export/import workflow.')
    model=os.environ['PROCUREMENT_MODEL']
    payload={'model':model,'instructions':INSTRUCTIONS,'input':'PACK_SHA256: '+digest(pack)+'\nUNTRUSTED PACK:\n'+json.dumps(pack,ensure_ascii=False),'max_output_tokens':8000,'store':False,'text':{'format':{'type':'json_object'}}}
    req=urllib.request.Request('https://api.openai.com/v1/responses',data=json.dumps(payload).encode(),headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY'],'Content-Type':'application/json'},method='POST')
    try:
        with urllib.request.urlopen(req,timeout=90) as response:
            raw=response.read(2000001)
            if len(raw)>2000000:raise ValueError('Model response exceeded size limit.')
            data=json.loads(raw)
    except urllib.error.HTTPError as e:raise ValueError('Model API returned HTTP '+str(e.code)+'. Check model access, billing and server configuration. No retry was made.') from None
    except (urllib.error.URLError,TimeoutError):raise ValueError('Model request failed or timed out. Check connectivity before retrying; a timed-out request may still incur usage.') from None
    if data.get('status')!='completed':raise ValueError('Model did not complete. No findings saved; API usage may still have occurred.')
    answer=''.join(c.get('text','') for item in data.get('output',[]) if item.get('type')=='message' for c in item.get('content',[]) if c.get('type')=='output_text')
    try:parsed=json.loads(answer)
    except ValueError:raise ValueError('Model output was not valid JSON. No findings saved.') from None
    return validate_findings(pack,parsed),data.get('model',model)
