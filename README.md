# THUEOTP.COM — Official REST API SDK & Examples (Python / Node.js)

[![OpenAPI 3.0](https://img.shields.io/badge/OpenAPI-3.0.3-3D3E78?style=flat-square)](https://thueotp.com/v1.json)
[![AI Docs](https://img.shields.io/badge/AI%20Docs-v1.md-047857?style=flat-square)](https://thueotp.com/v1.md)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat-square)](./python/thueotp.py)
[![Node.js 18+](https://img.shields.io/badge/Node.js-18%2B-339933?style=flat-square)](./node/thueotp.mjs)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square)](./LICENSE)

Thư viện mẫu **không cần cài thêm thư viện ngoài (zero-dependency)** giúp lập trình viên và công cụ tự động hóa tích hợp **API thuê SIM nhận mã SMS / Voice OTP tự động 24/7** của [THUEOTP.COM](https://thueotp.com).

- **Website:** https://thueotp.com
- **Swagger UI (Test trực tiếp):** https://thueotp.com/docs_api
- **OpenAPI JSON Schema:** https://thueotp.com/v1.json
- **Markdown cho AI (Cursor / Claude / ChatGPT / Codex):** https://thueotp.com/v1.md
- **Tiếp thị liên kết (Hoa hồng 5% trọn đời):** https://thueotp.com/affiliates
- **Hỗ trợ kỹ thuật 24/7:** Telegram [@smscodevn](https://t.me/smscodevn)

---

## Tính năng chính của API `v1`

- **Base URL:** `https://api.thueotp.com/api/v1`
- **3 Server SIM độc lập:** Việt Nam (Kho 1 / Kho 2) và hơn **200+ quốc gia** quốc tế.
- **Tự động hoàn tiền 100%** sau 20 phút nếu không nhận được OTP, hoặc gọi `/cancel` sau 2–5 phút tùy kho.
- Hỗ trợ lọc **nhà mạng** (`Viettel`, `Vina`, `Mobi`…), **đầu số** (`prefix`), chọn **kho giá** (`tierId`) trên Server 2 & 3.

---

## 1. Dùng nhanh với Python 3 (không cần `pip install`)

```bash
export THUEOTP_TOKEN="YOUR_API_TOKEN"
python python/example_rent_otp.py
```

Hoặc nhúng trực tiếp [python/thueotp.py](./python/thueotp.py) vào project của bạn:

```python
import os
from python.thueotp import ThueOTPClient

client = ThueOTPClient(os.environ["THUEOTP_TOKEN"])

# 1. Kiểm tra số dư (VNĐ)
print(client.balance())

# 2. Lấy danh sách dịch vụ Việt Nam (Server 1)
services = client.get_services(country="VN", server="1")
print(f"Tìm thấy {len(services)} dịch vụ")

# 3. Thuê số & tự động chờ mã OTP (poll mỗi 3 giây)
order = client.buy(country="VN", service_id=services[0]["id"], server="1")
print("Số vừa thuê:", order["phoneNum"], "| requestId:", order["requestId"])

otp = client.wait_for_otp(order["requestId"], timeout_sec=180, poll_interval_sec=3)
if otp:
    print("Mã OTP:", otp["code"], "| Tin nhắn:", otp.get("message"))
else:
    print("Hết thời gian chờ — thử hủy số:", client.cancel(order["requestId"]))
```

---

## 2. Dùng nhanh với Node.js 18+ (không cần `npm install`)

```bash
export THUEOTP_TOKEN="YOUR_API_TOKEN"
node node/example_rent_otp.mjs
```

Hoặc import [node/thueotp.mjs](./node/thueotp.mjs):

```js
import { ThueOTPClient } from './node/thueotp.mjs';

const client = new ThueOTPClient(process.env.THUEOTP_TOKEN);

const bal = await client.balance();
console.log('Số dư:', bal.balance, 'VNĐ');

const services = await client.getServices({ country: 'VN', server: '1' });
const order = await client.buy({ country: 'VN', serviceId: services[0].id, server: '1' });
console.log('Số thuê:', order.phoneNum, 'requestId:', order.requestId);

const otp = await client.waitForOtp(order.requestId, { timeoutSec: 180, pollIntervalSec: 3 });
if (otp) {
  console.log('Mã OTP:', otp.code);
} else {
  console.log('Hủy đơn:', await client.cancel(order.requestId));
}
```

---

## 3. Gọi nhanh bằng cURL

```bash
# Kiểm tra số dư
curl "https://api.thueotp.com/api/v1/balance?token=YOUR_API_TOKEN"

# Danh sách quốc gia (Server 1)
curl "https://api.thueotp.com/api/v1/getcountries?server=1"

# Danh sách dịch vụ Việt Nam (Server 1)
curl "https://api.thueotp.com/api/v1/getservices?server=1&country=VN"

# Thuê số (VD: serviceId=1)
curl "https://api.thueotp.com/api/v1/buy?token=YOUR_API_TOKEN&server=1&country=VN&serviceId=1"

# Lấy mã OTP theo requestId
curl "https://api.thueotp.com/api/v1/getcode?token=YOUR_API_TOKEN&requestId=REQUEST_ID"

# Hủy số & hoàn tiền
curl "https://api.thueotp.com/api/v1/cancel?token=YOUR_API_TOKEN&requestId=REQUEST_ID"
```

---

## 4. Tích hợp nhanh bằng AI Coding (Cursor / Codex / Claude)

Mở [https://thueotp.com/v1.md](https://thueotp.com/v1.md) (nếu đã đăng nhập, tài liệu sẽ tự điền sẵn API Token của bạn) và dán vào AI để tạo script theo đúng quy trình bạn cần.

---

## Chạy bộ test kiểm thử nội bộ (Mock Server)

```bash
python tests/test_sdk.py
node tests/test_sdk.mjs
```

> **Lưu ý bảo mật:** Luôn truyền `THUEOTP_TOKEN` qua biến môi trường (`.env`), không commit API Token lên repository công khai.
