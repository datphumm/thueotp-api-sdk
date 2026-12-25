"""Zero-dependency Python 3 client for THUEOTP.COM REST API v1.

Docs: https://thueotp.com/docs_api | OpenAPI: https://thueotp.com/v1.json
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


class ThueOTPError(RuntimeError):
    """Raised when THUEOTP API returns an error status or JSON error field."""

    def __init__(self, message: str, status_code: int = 0, payload: Any = None) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.payload = payload


class ThueOTPClient:
    def __init__(
        self,
        token: str,
        base_url: str = "https://api.thueotp.com/api/v1",
        timeout: float = 20.0,
    ) -> None:
        token = (token or "").strip()
        if not token:
            raise ValueError("API token is required")
        self.token = token
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _request(
        self,
        path: str,
        params: dict[str, Any] | None = None,
        *,
        auth: bool = True,
        method: str = "GET",
    ) -> Any:
        query: dict[str, str] = {}
        if auth:
            query["token"] = self.token
        if params:
            for k, v in params.items():
                if v is not None and v != "":
                    query[k] = str(v)

        url = f"{self.base_url}/{path.lstrip('/')}"
        data = None
        headers = {"Accept": "application/json", "User-Agent": "thueotp-api-sdk-python/1.0"}

        if method.upper() == "POST":
            data = json.dumps(query).encode("utf-8")
            headers["Content-Type"] = "application/json"
        elif query:
            url = f"{url}?{urllib.parse.urlencode(query)}"

        req = urllib.request.Request(url, data=data, headers=headers, method=method.upper())
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                status = resp.status
        except urllib.error.HTTPError as exc:
            raw = exc.read().decode("utf-8", errors="replace")
            payload = self._safe_json(raw)
            msg = (payload.get("message") or payload.get("error")) if isinstance(payload, dict) else raw
            raise ThueOTPError(f"HTTP {exc.code}: {msg}", status_code=exc.code, payload=payload) from exc

        payload = self._safe_json(raw)
        if isinstance(payload, dict) and payload.get("error"):
            msg = payload.get("message") or payload.get("error")
            raise ThueOTPError(str(msg), status_code=status, payload=payload)
        return payload

    @staticmethod
    def _safe_json(raw: str) -> Any:
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return {"raw": raw}

    def balance(self) -> dict[str, Any]:
        return self._request("/balance", auth=True)

    def get_countries(self, server: str = "1", nocache: bool = False) -> Any:
        return self._request("/getcountries", {"server": server, "nocache": "1" if nocache else None}, auth=False)

    def get_services(self, country: str = "VN", server: str = "1", nocache: bool = False) -> list[dict[str, Any]]:
        return self._request(
            "/getservices",
            {"server": server, "country": country, "nocache": "1" if nocache else None},
            auth=True,
        )

    def get_operators(self, country: str = "VN", server: str = "1") -> dict[str, Any]:
        return self._request("/getoperators", {"server": server, "country": country}, auth=False)

    def get_prices(self, country: str = "10", service: str = "go", server: str = "2") -> list[dict[str, Any]]:
        return self._request("/getprices", {"server": server, "country": country, "service": service}, auth=False)

    def buy(
        self,
        country: str,
        service_id: int | str,
        *,
        server: str = "1",
        carrier: str | None = None,
        prefix: str | None = None,
        tier_id: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "/buy",
            {
                "server": server,
                "country": country,
                "serviceId": service_id,
                "carrier": carrier,
                "prefix": prefix,
                "tierId": tier_id,
            },
            auth=True,
        )

    def get_code(self, request_id: str | int) -> dict[str, Any]:
        return self._request("/getcode", {"requestId": request_id}, auth=True)

    def cancel(self, request_id: str | int) -> dict[str, Any]:
        return self._request("/cancel", {"requestId": request_id}, auth=True)

    def wait_for_otp(
        self,
        request_id: str | int,
        *,
        timeout_sec: float = 180.0,
        poll_interval_sec: float = 3.0,
    ) -> dict[str, Any] | None:
        """Poll /getcode until status == 11 (completed) with a code, or return None on timeout/cancel."""
        deadline = time.monotonic() + timeout_sec
        while time.monotonic() < deadline:
            res = self.get_code(request_id)
            status = res.get("status")
            if status == 11 and res.get("code"):
                return res
            if status == 8 or res.get("statusText") in ("canceled", "expired"):
                return None
            time.sleep(poll_interval_sec)
        return None
