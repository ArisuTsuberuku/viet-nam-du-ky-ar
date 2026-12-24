import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const code = readFileSync(new URL('../public/app/httpRoomClient.js', import.meta.url), 'utf8');
const { OnlineApiMonopolyClient } = await import(`data:text/javascript;base64,${Buffer.from(code).toString('base64')}`);
const MIN = 60_000;
const settle = () => new Promise((r) => setTimeout(r, 20));

function client(reply) {
  const c = new OnlineApiMonopolyClient();
  Object.assign(c, { roomCode: 'ABCD', reconnectToken: 't', version: 5, calls: 0 });
  globalThis.fetch = async () => { c.calls++; return Response.json(reply().body, { status: reply().status || 200 }); };
  c.quiet = (min) => { c._lastActiveAt = Date.now() - min * MIN; };
  return c;
}
const same = () => ({ body: { ok: true, version: 5, hasUpdates: false, events: [], shouldBotAct: false } });

test('phòng yên ắng thì hỏi thưa dần rồi ngừng, ván đang chơi giữ nhịp cũ', () => {
  const c = client(same);
  assert.equal(c._getAdaptivePollDelayMs(), 2500);
  c.lastPhase = 'AWAIT_ROLL';
  assert.equal(c._getAdaptivePollDelayMs(), 1500);
  for (const [min, delay] of [[3, 5000], [11, 30000], [61, 0]]) { c.quiet(min); assert.equal(c._getAdaptivePollDelayMs(), delay); }
});

test('quay lại sau khi đã ngừng thì hỏi ngay một lần và chạy tiếp nhịp thường', async () => {
  const c = client(same);
  c.quiet(90);
  c._scheduleNextPoll();
  assert.equal(c._pollTimer, null);
  c._wake();
  await settle();
  assert.equal(c.calls, 1);
  assert.ok(c._pollTimer);
  assert.equal(c._getAdaptivePollDelayMs(), 2500);
  c._wake(); // đang ở nhịp thường, chạm liên tục không sinh thêm lượt hỏi
  await settle();
  assert.equal(c.calls, 1);
  c.clearSession();
});

test('có diễn biến mới thì về nhịp thường', async () => {
  const c = client(() => ({ body: { ok: true, version: 6, hasUpdates: true, events: [], statePatch: { phase: 'WAITING' }, shouldBotAct: false } }));
  c.quiet(30);
  await c._pollOnce();
  assert.equal(c._getAdaptivePollDelayMs(), 2500);
});

test('phòng đã hết hạn: báo một lần, thôi hỏi và thôi gọi bước Bot', async () => {
  const c = client(() => ({ status: 400, body: { ok: false, error: 'hết hạn' } }));
  const told = [];
  c.on('action_error', (e) => told.push(e.message));
  c.shouldBotAct = true;
  await c._pollOnce();
  assert.ok(c._getAdaptivePollDelayMs() > 0); // một lần trục trặc chưa ngừng
  await c._pollOnce();
  await c._pollOnce();
  assert.equal(c._getAdaptivePollDelayMs(), 0);
  assert.equal(c.shouldBotAct, false);
  c._wake();
  await settle();
  assert.equal(c.calls, 4);
  assert.deepEqual(told, ['hết hạn']);
  assert.equal(c._pollTimer, null);
});
