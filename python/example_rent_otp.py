"""Runnable example: check balance, rent a VN number on Server 1, poll OTP, cancel on timeout."""

from __future__ import annotations

import os
import sys

from thueotp import ThueOTPClient, ThueOTPError


def main() -> int:
    token = os.environ.get("THUEOTP_TOKEN", "").strip()
    if not token:
        print("Set THUEOTP_TOKEN env var first, e.g.: export THUEOTP_TOKEN='...'", file=sys.stderr)
        return 1

    country = os.environ.get("THUEOTP_COUNTRY", "VN")
    service_id = os.environ.get("THUEOTP_SERVICE_ID", "1")
    server = os.environ.get("THUEOTP_SERVER", "1")

    client = ThueOTPClient(token)
    try:
        bal = client.balance()
        print(f"Account: {bal.get('userName')} | Balance: {bal.get('balance'):,} VND")

        order = client.buy(country=country, service_id=service_id, server=server)
        req_id = order["requestId"]
        print(f"Rented: {order['phoneNum']} | requestId={req_id} | price={order.get('price')} VND")

        otp = client.wait_for_otp(req_id, timeout_sec=180, poll_interval_sec=3)
        if otp:
            print(f"OTP received: {otp['code']} | SMS: {otp.get('message', '')}")
            return 0

        print("No OTP received before timeout — attempting cancel...")
        print("Cancel response:", client.cancel(req_id))
        return 2
    except ThueOTPError as err:
        print(f"API error: {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
