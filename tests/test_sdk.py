"""Self-contained mock HTTP tests for python/thueotp.py."""

from __future__ import annotations

import http.server
import json
import os
import sys
import threading
import urllib.parse

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "python"))
from thueotp import ThueOTPClient, ThueOTPError


class MockHandler(http.server.BaseHTTPRequestHandler):
    poll_count = 0

    def log_message(self, format: str, *args: object) -> None:
        return

    def _send(self, code: int, body: object) -> None:
        raw = json.dumps(body).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(parsed.query)
        path = parsed.path

        if path == "/api/v1/balance":
            if q.get("token") != ["test_tok"]:
                return self._send(401, {"error": "bad_token"})
            return self._send(200, {"userName": "demo_user", "balance": 150000})

        if path == "/api/v1/getservices":
            return self._send(200, [{"id": 1, "country": "VN", "serviceName": "Gmail", "price": 3850}])

        if path == "/api/v1/buy":
            assert q.get("country") == ["VN"] and q.get("serviceId") == ["1"]
            return self._send(200, {"requestId": "99001", "phoneNum": "84912345678", "price": 3850, "ttl": 1200})

        if path == "/api/v1/getcode":
            MockHandler.poll_count += 1
            if MockHandler.poll_count < 2:
                return self._send(200, {"status": 0, "statusText": "waiting", "code": None})
            return self._send(200, {"status": 11, "statusText": "completed", "code": "482910", "message": "G-482910"})

        if path == "/api/v1/cancel":
            return self._send(200, {"ok": True, "status": "canceled", "refundedAmount": 3850})

        self._send(404, {"error": "not_found"})


def main() -> None:
    srv = http.server.HTTPServer(("127.0.0.1", 0), MockHandler)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    try:
        base = f"http://127.0.0.1:{port}/api/v1"
        c = ThueOTPClient("test_tok", base_url=base)
        assert c.balance()["balance"] == 150000
        assert c.get_services("VN")[0]["id"] == 1
        order = c.buy("VN", 1)
        assert order["requestId"] == "99001"
        otp = c.wait_for_otp("99001", timeout_sec=5, poll_interval_sec=0.05)
        assert otp is not None and otp["code"] == "482910"
        assert c.cancel("99001")["ok"] is True

        bad = ThueOTPClient("wrong", base_url=base)
        try:
            bad.balance()
            raise AssertionError("Expected ThueOTPError on bad token")
        except ThueOTPError as err:
            assert err.status_code == 401
        print("Python SDK tests passed")
    finally:
        srv.shutdown()


if __name__ == "__main__":
    main()
