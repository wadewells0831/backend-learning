"""用 Python 标准库学习 HTTP 请求、路由和 JSON 响应。"""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        # 例如 /hello?name=小明，路径决定走哪个接口，参数决定返回什么。
        url = urlsplit(self.path)
        if url.path == "/health":
            self.send_json(200, {"status": "ok"})
        elif url.path == "/hello":
            params = parse_qs(url.query)
            name = params.get("name", ["世界"])[0].strip() or "世界"
            self.send_json(200, {"message": f"你好，{name}！"})
        else:
            self.send_json(404, {"error": "未找到接口"})

    def send_json(self, status, data):
        # Content-Length 按字节计算，所以先把中文编码成 UTF-8。
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 8000), Handler) as server:
        print("本地服务已启动，打开 http://127.0.0.1:8000/hello 试试。按 Ctrl+C 停止。")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\n服务已停止。")
