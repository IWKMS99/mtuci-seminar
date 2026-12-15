"""Single process HTTP messenger. Python 3.11+."""
import base64
import datetime as dt
import hashlib
import hmac
import json
import os
import re
import secrets
import signal
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs

lock = threading.RLock()
users, names, chats, messages = {}, {}, {}, {}
secret = secrets.token_bytes(32)
instance = secrets.token_hex(8)
codes = {400:'invalid_request',401:'unauthorized',404:'not_found',409:'conflict',
         413:'payload_too_large',415:'unsupported_media_type',
         500:'internal_error',503:'unavailable'}


class Reject(Exception):
    pass


def require(ok, status=400):
    if not ok:
        raise Reject(status)


def string(value, maxlen, blank=False):
    require(isinstance(value, str) and len(value) <= maxlen)
    require(blank or value.strip())
    value.encode('utf8')
    return value


def identifier(value):
    require(isinstance(value, str) and str(uuid.UUID(value)) == value.lower())
    return value.lower()


def record(**fields):
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec='microseconds')
    return dict(id=str(uuid.uuid4()), created_at=now.replace('+00:00','Z'), **fields)


def page(rows, query, scope):
    require(set(query) <= {'cursor','limit'} and all(len(v)==1 for v in query.values()))
    raw = query.get('limit',['50'])[0]
    require(re.fullmatch('[0-9]{1,3}',raw) and 1 <= int(raw) <= 100)
    limit = int(raw)
    def key(row):
        return row['created_at'],row['id']
    def signature(data):
        return hmac.digest(secret,scope.encode()+b'|'+data,'sha256')
    rows = sorted(rows,key=key)
    if 'cursor' in query:
        token = query['cursor'][0]
        require(re.fullmatch('[a-zA-Z0-9_=-]{1,400}',token))
        decoded = base64.b64decode(token,altchars=b'-_',validate=True)
        data = decoded[32:]
        require(hmac.compare_digest(decoded[:32],signature(data)))
        last = tuple(json.loads(data))
        rows = [r for r in rows if key(r)>last]
    cursor = None
    if len(rows)>limit:
        data = json.dumps(key(rows[limit-1])).encode()
        cursor = base64.urlsafe_b64encode(signature(data)+data).decode()
    return 200,dict(items=rows[:limit],next_cursor=cursor)


# FR-1..FR-7 in docs/01-requirements.md. US-6 is the message POST.
def dispatch(method,path,query,headers,body):
    if method=='GET' and path in ('/health/live','/health/ready'):
        return 200,{'status':'ok'}
    require(path.startswith('/api/v1/'),404)
    path = path[7:]
    if method=='POST' and path=='/users':
        require(set(body)=={'username','display_name'})
        username = string(body['username'],32)
        require(re.fullmatch('[a-z0-9_]{3,32}',username))
        display = string(body['display_name'],100)
        require(username not in names,409)
        user = record(username=username,display_name=display)
        users[user['id']] = user
        names[username] = user['id']
        return 201,user
    uid = headers.get('X-User-Id','').lower()
    require(uid in users,401)
    if path=='/users/me' and method=='GET':
        return 200,users[uid]
    if path=='/chats':
        if method=='GET':
            return page((c for c in chats.values() if uid in c['member_ids']),query,uid+path)
        require(method=='POST',404)
        require(set(body)=={'title','member_ids'})
        members = body['member_ids']
        require(isinstance(members,list) and 1 <= len(members) <= 100)
        members = [identifier(x) for x in members]
        require(uid in members and len(set(members))==len(members) and set(members)<=users.keys())
        chat = record(title=string(body['title'],100),member_ids=members)
        chats[chat['id']] = chat
        messages[chat['id']] = []
        return 201,chat
    match = re.fullmatch('/chats/([^/]+)(/messages)?',path)
    require(match,404)
    cid = identifier(match[1])
    require(cid in chats and uid in chats[cid]['member_ids'],404)
    if not match[2]:
        require(method=='GET',404)
        return 200,chats[cid]
    if method=='GET':
        return page(messages[cid],query,path)
    require(method=='POST',404)
    require(set(body)=={'text'})
    msg = record(chat_id=cid,sender_id=uid,text=string(body['text'],4000))
    messages[cid].append(msg)
    return 201,msg


class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def handle_api(self):
        rid = uuid.uuid4().hex
        self.connection.settimeout(10)
        self.extra = {}
        try:
            url = urlsplit(self.path)
            query = parse_qs(url.query,keep_blank_values=True,max_num_fields=10)
            body = {}
            if self.command=='POST':
                length = int(self.headers.get('Content-Length','0'))
                require(length>=0)
                require(length<=131072,413)
                require(self.headers.get_content_type()=='application/json',415)
                body = json.loads(self.rfile.read(length).decode('utf8'))
                require(isinstance(body,dict))
            with lock:
                status,data = dispatch(self.command,url.path,query,self.headers,body)
        except (ValueError,RecursionError,TimeoutError):
            status,data = 400,None
        except Reject as e:
            status,data = e.args[0],None
        except Exception:
            status,data = 500,None
        if status>=400:
            data = dict(error=dict(code=codes[status],message=codes[status].replace('_',' '),request_id=rid))
        payload = json.dumps(data,ensure_ascii=False).encode()
        print(rid,self.command,status,flush=True)
        self.send_response(status)
        self.send_header('Content-Type','application/json')
        self.send_header('Content-Length',str(len(payload)))
        self.send_header('X-Request-Id',rid)
        self.send_header('X-Instance-Id',instance)
        for k,v in self.extra.items():
            self.send_header(k,v)
        self.end_headers()
        self.wfile.write(payload)

    do_GET = do_POST = do_DELETE = handle_api


if __name__=='__main__':
    server = ThreadingHTTPServer((os.getenv('HOST','127.0.0.1'),int(os.getenv('PORT','8080'))),Handler)
    signal.signal(signal.SIGTERM,lambda *_: threading.Thread(target=server.shutdown).start())
    with server:
        server.serve_forever(poll_interval=0.15)
