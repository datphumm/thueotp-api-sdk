import assert from 'node:assert/strict';
import http from 'node:http';
import { ThueOTPClient, ThueOTPError } from '../node/thueotp.mjs';

let pollCount = 0;

const server = http.createServer((req, res) => {
  const u = new URL(req.url, 'http://127.0.0.1');
  const send = (code, body) => {
    res.writeHead(code, { 'Content-Type': 'application/json' });
    res.end(JSON.stringify(body));
  };

  if (u.pathname === '/api/v1/balance') {
    if (u.searchParams.get('token') !== 'test_tok') return send(401, { error: 'bad_token' });
    return send(200, { userName: 'demo_user', balance: 150000 });
  }
  if (u.pathname === '/api/v1/getservices') {
    return send(200, [{ id: 1, country: 'VN', serviceName: 'Gmail', price: 3850 }]);
  }
  if (u.pathname === '/api/v1/buy') {
    assert.equal(u.searchParams.get('country'), 'VN');
    assert.equal(u.searchParams.get('serviceId'), '1');
    return send(200, { requestId: '99001', phoneNum: '84912345678', price: 3850, ttl: 1200 });
  }
  if (u.pathname === '/api/v1/getcode') {
    pollCount++;
    if (pollCount < 2) return send(200, { status: 0, statusText: 'waiting', code: null });
    return send(200, { status: 11, statusText: 'completed', code: '482910', message: 'G-482910' });
  }
  if (u.pathname === '/api/v1/cancel') {
    return send(200, { ok: true, status: 'canceled', refundedAmount: 3850 });
  }
  send(404, { error: 'not_found' });
});

await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
const { port } = server.address();
const baseUrl = `http://127.0.0.1:${port}/api/v1`;

try {
  const c = new ThueOTPClient('test_tok', { baseUrl });
  assert.equal((await c.balance()).balance, 150000);
  assert.equal((await c.getServices({ country: 'VN' }))[0].id, 1);
  const order = await c.buy({ country: 'VN', serviceId: 1 });
  assert.equal(order.requestId, '99001');
  const otp = await c.waitForOtp('99001', { timeoutSec: 5, pollIntervalSec: 0.05 });
  assert.equal(otp?.code, '482910');
  assert.equal((await c.cancel('99001')).ok, true);

  const bad = new ThueOTPClient('wrong', { baseUrl });
  await assert.rejects(() => bad.balance(), (err) => err instanceof ThueOTPError && err.statusCode === 401);
  console.log('Node.js SDK tests passed');
} finally {
  server.close();
}
