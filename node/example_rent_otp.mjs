import { ThueOTPClient, ThueOTPError } from './thueotp.mjs';

const token = (process.env.THUEOTP_TOKEN || '').trim();
if (!token) {
  console.error("Set THUEOTP_TOKEN env var first, e.g.: export THUEOTP_TOKEN='...'");
  process.exit(1);
}

const country = process.env.THUEOTP_COUNTRY || 'VN';
const serviceId = process.env.THUEOTP_SERVICE_ID || '1';
const server = process.env.THUEOTP_SERVER || '1';

const client = new ThueOTPClient(token);

try {
  const bal = await client.balance();
  console.log(`Account: ${bal.userName} | Balance: ${Number(bal.balance).toLocaleString('vi-VN')} VND`);

  const order = await client.buy({ country, serviceId, server });
  console.log(`Rented: ${order.phoneNum} | requestId=${order.requestId} | price=${order.price} VND`);

  const otp = await client.waitForOtp(order.requestId, { timeoutSec: 180, pollIntervalSec: 3 });
  if (otp) {
    console.log(`OTP received: ${otp.code} | SMS: ${otp.message || ''}`);
    process.exit(0);
  }

  console.log('No OTP received before timeout — attempting cancel...');
  console.log('Cancel response:', await client.cancel(order.requestId));
  process.exit(2);
} catch (err) {
  console.error(err instanceof ThueOTPError ? `API error: ${err.message}` : err);
  process.exit(1);
}
