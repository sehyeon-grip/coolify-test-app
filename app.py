"""Coolify 배포 테스트용 미니 웹 서비스.

외부 의존성 없이 Python 표준 라이브러리만 사용한다.
- GET /        : 컨테이너 정보(호스트명, 시간, 환경변수)를 보여주는 HTML 페이지
- GET /health  : 헬스체크 (200 OK, JSON)
- GET /api/info: 컨테이너 정보 JSON
"""

import json
import os
import socket
from datetime import datetime, timezone
from http.server import HTTPServer, BaseHTTPRequestHandler

PORT = int(os.environ.get("PORT", "8000"))
APP_NAME = os.environ.get("APP_NAME", "coolify-test-app")
APP_MESSAGE = os.environ.get("APP_MESSAGE", "Coolify 배포 성공! 🎉")

START_TIME = datetime.now(timezone.utc)
request_count = 0


def container_info():
    return {
        "app": APP_NAME,
        "message": APP_MESSAGE,
        "hostname": socket.gethostname(),
        "started_at": START_TIME.isoformat(),
        "now": datetime.now(timezone.utc).isoformat(),
        "request_count": request_count,
        "python_env": {
            k: v for k, v in os.environ.items()
            if k in ("PORT", "APP_NAME", "APP_MESSAGE", "HOSTNAME")
        },
    }


PAGE_TEMPLATE = """<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{app}</title>
  <style>
    body {{
      font-family: -apple-system, "Apple SD Gothic Neo", sans-serif;
      background: #0f172a; color: #e2e8f0;
      display: flex; align-items: center; justify-content: center;
      min-height: 100vh; margin: 0;
    }}
    .card {{
      background: #1e293b; border-radius: 16px; padding: 2.5rem 3rem;
      box-shadow: 0 10px 30px rgba(0,0,0,.4); max-width: 540px;
    }}
    h1 {{ margin: 0 0 .5rem; font-size: 1.6rem; }}
    .msg {{ color: #34d399; font-size: 1.1rem; margin-bottom: 1.5rem; }}
    table {{ border-collapse: collapse; width: 100%; font-size: .9rem; }}
    td {{ padding: .4rem .6rem; border-bottom: 1px solid #334155; }}
    td:first-child {{ color: #94a3b8; white-space: nowrap; }}
    code {{ color: #fbbf24; }}
  </style>
</head>
<body>
  <div class="card">
    <h1>{app}</h1>
    <div class="msg">{message}</div>
    <table>
      <tr><td>호스트명</td><td><code>{hostname}</code></td></tr>
      <tr><td>시작 시각</td><td>{started_at}</td></tr>
      <tr><td>현재 시각</td><td>{now}</td></tr>
      <tr><td>누적 요청 수</td><td>{request_count}</td></tr>
    </table>
    <p style="color:#64748b;font-size:.8rem;margin-bottom:0">
      /health 와 /api/info 엔드포인트도 있어요.
    </p>
  </div>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, content_type, body):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        global request_count
        request_count += 1
        info = container_info()

        if self.path == "/health":
            self._send(200, "application/json", json.dumps({"status": "ok"}))
        elif self.path == "/api/info":
            self._send(200, "application/json", json.dumps(info, ensure_ascii=False, indent=2))
        elif self.path == "/":
            self._send(200, "text/html", PAGE_TEMPLATE.format(**info))
        else:
            self._send(404, "application/json", json.dumps({"error": "not found"}))

    def log_message(self, fmt, *args):
        print(f"[{datetime.now(timezone.utc).isoformat()}] {self.address_string()} {fmt % args}")


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", PORT), Handler)
    print(f"{APP_NAME} listening on 0.0.0.0:{PORT}")
    server.serve_forever()
