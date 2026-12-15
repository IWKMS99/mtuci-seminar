import json, uuid
from urllib.request import Request, urlopen

def request(path, data=None, user=''):
    body = None if data is None else json.dumps(data).encode()
    req = Request('http://127.0.0.1:8080/api/v1/'+path,body,
                  {'Content-Type':'application/json','X-User-Id':user})
    with urlopen(req,timeout=5) as r:
        obj = json.load(r)
        print(path, r.status, obj)
        return obj

a,b = [request('users',dict(username='u'+uuid.uuid4().hex[:12],display_name=name))['id']
       for name in ['Алиса','Борис']]
room = request('chats',dict(title='Анализ',member_ids=[a,b]),a)
path = 'chats/'+room['id']+'/messages'
msg = request(path,dict(text='Когда консультация?'),a)
assert request(path,user=b)['items']==[msg]
print('PASS demo')
