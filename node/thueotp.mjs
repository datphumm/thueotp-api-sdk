/**
 * Zero-dependency Node.js 18+ client for THUEOTP.COM REST API v1.
 * Docs: https://thueotp.com/docs_api | OpenAPI: https://thueotp.com/v1.json
 */

export class ThueOTPError extends Error {
  constructor(message, { statusCode = 0, payload = null } = {}) {
    super(message);
    this.name = 'ThueOTPError';
    this.statusCode = statusCode;
    this.payload = payload;
  }
}

export class ThueOTPClient {
  constructor(token, { baseUrl = 'https://api.thueotp.com/api/v1', timeoutMs = 20000 } = {}) {
    const clean = String(token || '').trim();
    if (!clean) throw new Error('API token is required');
    this.token = clean;
    this.baseUrl = String(baseUrl).replace(/\/+$/, '');
    this.timeoutMs = timeoutMs;
  }

  async _request(path, params = {}, { auth = true, method = 'GET' } = {}) {
    const query = {};
    if (auth) query.token = this.token;
    for (const [k, v] of Object.entries(params || {})) {
      if (v !== undefined && v !== null && v !== '') query[k] = String(v);
    }

    const upper = method.toUpperCase();
    let url = `${this.baseUrl}/${String(path).replace(/^\/+/, '')}`;
    const init = {
      method: upper,
      headers: { Accept: 'application/json', 'User-Agent': 'thueotp-api-sdk-node/1.0' },
      signal: AbortSignal.timeout(this.timeoutMs),
    };

    if (upper === 'POST') {
      init.headers['Content-Type'] = 'application/json';
      init.body = JSON.stringify(query);
    } else if (Object.keys(query).length > 0) {
      url += `?${new URLSearchParams(query).toString()}`;
    }

    const res = await fetch(url, init);
    const raw = await res.text();
    let payload;
    try {
      payload = JSON.parse(raw);
    } catch {
      payload = { raw };
    }

    if (!res.ok) {
      const msg = (payload && (payload.message || payload.error)) || raw || `HTTP ${res.status}`;
      throw new ThueOTPError(`HTTP ${res.status}: ${msg}`, { statusCode: res.status, payload });
    }
    if (payload && typeof payload === 'object' && !Array.isArray(payload) && payload.error) {
      throw new ThueOTPError(String(payload.message || payload.error), { statusCode: res.status, payload });
    }
    return payload;
  }

  balance() {
    return this._request('/balance', {}, { auth: true });
  }

  getCountries({ server = '1', nocache = false } = {}) {
    return this._request('/getcountries', { server, nocache: nocache ? '1' : undefined }, { auth: false });
  }

  getServices({ country = 'VN', server = '1', nocache = false } = {}) {
    return this._request('/getservices', { server, country, nocache: nocache ? '1' : undefined }, { auth: true });
  }

  getOperators({ country = 'VN', server = '1' } = {}) {
    return this._request('/getoperators', { server, country }, { auth: false });
  }

  getPrices({ country = '10', service = 'go', server = '2' } = {}) {
    return this._request('/getprices', { server, country, service }, { auth: false });
  }

  buy({ country, serviceId, server = '1', carrier, prefix, tierId } = {}) {
    return this._request('/buy', { server, country, serviceId, carrier, prefix, tierId }, { auth: true });
  }

  getCode(requestId) {
    return this._request('/getcode', { requestId }, { auth: true });
  }

  cancel(requestId) {
    return this._request('/cancel', { requestId }, { auth: true });
  }

  async waitForOtp(requestId, { timeoutSec = 180, pollIntervalSec = 3 } = {}) {
    const deadline = Date.now() + timeoutSec * 1000;
    while (Date.now() < deadline) {
      const res = await this.getCode(requestId);
      if (res?.status === 11 && res?.code) return res;
      if (res?.status === 8 || res?.statusText === 'canceled' || res?.statusText === 'expired') return null;
      await new Promise((r) => setTimeout(r, pollIntervalSec * 1000));
    }
    return null;
  }
}
