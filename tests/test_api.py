import unittest, threading, json, uuid
from http.client import HTTPConnection
from src import server


class Seminar(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.http = server.ThreadingHTTPServer(('127.0.0.1', 0), server.Handler)
        threading.Thread(target=cls.http.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown()
        cls.http.server_close()

    def call(self, path, expected, data=None, uid=None):
        headers = {'Content-Type':'application/json', 'X-User-Id':uid or self.a}
        body = json.dumps(data).encode() if data is not None else None
        c = HTTPConnection(*self.http.server_address, timeout=5)
        try:
            c.request('POST' if body else 'GET', '/api/v1/'+path, body, headers)
            r = c.getresponse()
            obj = json.loads(r.read())
            self.assertEqual(r.status, expected)
            rid = r.getheader('X-Request-Id')
            self.assertRegex(rid, '^[0-9a-f]{32}$')
            if expected >= 400:
                self.assertEqual(obj['error']['request_id'], rid)
            return obj
        finally:
            c.close()

    def setUp(self):
        for d in (server.users, server.names, server.chats, server.messages):
            d.clear()
        self.a = ''
        self.a, self.b, self.x = [self.call('users', 201, dict(username=n, display_name=d))['id']
                                  for n,d in [('alice','Алиса'), ('boris','Борис'), ('outsider','Иван')]]
        self.room = self.call('chats', 201, dict(title='Анализ', member_ids=[self.a,self.b]))
        self.chat = 'chats/'+self.room['id']
        self.path = self.chat+'/messages'

    def test_T6_publish(self):
        msg = self.call(self.path, 200, {'text':'Срок?'})
        self.assertEqual(msg['text'], 'Срок?')
        self.assertEqual(msg['sender_id'], self.a)
        self.assertEqual(msg['chat_id'], self.room['id'])
        self.assertEqual(uuid.UUID(msg['id']).version, 4)
        self.assertEqual(self.call(self.path,200,uid=self.b)['items'], [msg])

    def test_T6_blank(self):
        err = self.call(self.path,400,{'text':' '})['error']
        self.assertEqual((err['code'],err['message']), ('invalid_request','invalid request'))
        self.assertEqual(self.call(self.path,200)['items'], [])

    def test_repeat(self):
        ids = [self.call(self.path,201,{'text':'Hi'})['id'] for _ in range(2)]
        self.assertNotEqual(*ids)
        self.assertEqual(len(self.call(self.path,200)['items']),2)
