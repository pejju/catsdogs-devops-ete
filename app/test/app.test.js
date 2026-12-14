const test = require('node:test');
const assert = require('node:assert');
const { createApp } = require('../src/app');

async function withServer(fn) {
  const server = createApp().listen(0);
  const base = `http://127.0.0.1:${server.address().port}`;
  try { await fn(base); } finally { server.close(); }
}

test('GET /health returns UP', () => withServer(async (base) => {
  const res = await fetch(`${base}/health`);
  assert.strictEqual(res.status, 200);
  assert.strictEqual((await res.json()).status, 'UP');
}));

test('home page renders', () => withServer(async (base) => {
  const res = await fetch(base);
  assert.strictEqual(res.status, 200);
  assert.match(await res.text(), /Cats vs Dogs/);
}));

test('voting increments the count', () => withServer(async (base) => {
  const opts = { method: 'POST', headers: { accept: 'application/json' } };
  await fetch(`${base}/vote/cats`, opts);
  const res = await fetch(`${base}/vote/cats`, opts);
  assert.deepStrictEqual(await res.json(), { cats: 2, dogs: 0 });
}));

test('invalid animal is rejected', () => withServer(async (base) => {
  const res = await fetch(`${base}/vote/birds`, { method: 'POST' });
  assert.strictEqual(res.status, 400);
}));

test('/metrics exposes Prometheus metrics', () => withServer(async (base) => {
  const res = await fetch(`${base}/metrics`);
  assert.match(await res.text(), /http_requests_total/);
}));
