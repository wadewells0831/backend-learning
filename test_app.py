"""向本机测试服务器发送 HTTP 请求，检查接口返回的结果。"""

import json
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from threading import Thread
from urllib.parse import urlencode

from app import Handler


class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # 端口 0 让系统自动分配空闲端口。
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.thread.join()
        cls.server.server_close()

    def check_get(self, path, expected_status, expected_body):
        connection = HTTPConnection(*self.server.server_address, timeout=5)
        self.addCleanup(connection.close)
        connection.request("GET", path)
        response = connection.getresponse()

        self.assertEqual(response.status, expected_status)
        self.assertEqual(response.getheader("Content-Type"), "application/json; charset=utf-8")
        self.assertEqual(json.loads(response.read().decode("utf-8")), expected_body)

    def test_health(self):
        self.check_get("/health", 200, {"status": "ok"})

    def test_default_greeting(self):
        self.check_get("/hello", 200, {"message": "你好，世界！"})

    def test_chinese_name(self):
        query = urlencode({"name": "中文"})
        self.check_get(f"/hello?{query}", 200, {"message": "你好，中文！"})

    def test_unknown_path(self):
        self.check_get("/missing", 404, {"error": "未找到接口"})


if __name__ == "__main__":
    unittest.main()
