import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from cyberbench.client import Client, ClientError

class Handler(BaseHTTPRequestHandler):
    posts=0
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'{"data":[{"id":"mock"}]}')
    def do_POST(self):
        payload=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        type(self).posts+=1
        if payload["model"]=="flaky" and type(self).posts<3:
            self.send_error(503)
            return
        if payload["model"]=="long":
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b'{"message":"This model\'s maximum context length is 10 tokens"}')
            return
        if payload["model"]=="fail":
            self.send_error(503)
            return
        self.send_response(200)
        self.end_headers()
        self.wfile.write(json.dumps({"choices":[{"message":{"content":payload["messages"][0]["content"]},"finish_reason":"stop"}]}).encode())
    def log_message(self,*args):
        pass

class ClientTests(unittest.TestCase):
    def setUp(self):
        Handler.posts=0
        self.server=HTTPServer(("127.0.0.1",0),Handler)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True)
        self.thread.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.client=Client(f"http://127.0.0.1:{self.server.server_port}/v1",timeout=5)
    def test_models(self):
        self.assertEqual(self.client.models()["data"][0]["id"],"mock")
    def test_completion(self):
        result=self.client.complete("mock",[dict(role="user",content="fixture")])
        self.assertEqual(result["choices"][0]["message"]["content"],"fixture")
    def test_http_failure(self):
        with self.assertRaisesRegex(ClientError,"HTTP 503"):
            self.client.complete("fail",[])
        self.assertEqual(Handler.posts,1)
    def test_retry(self):
        self.client.max_retries=3
        self.client.backoff=0
        self.client.complete("flaky",[dict(role="user",content="x")])
        self.assertEqual(Handler.posts,3)
    def test_context_error_is_not_retried(self):
        self.client.max_retries=3
        with self.assertRaises(ClientError) as caught:
            self.client.complete("long",[])
        self.assertTrue(caught.exception.context_exceeded)
        self.assertEqual(Handler.posts,1)
