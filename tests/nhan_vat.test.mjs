import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { GraphGameEngine } from '../src/engine/GraphGameEngine.mjs';
import { CHARACTER_IDS, PLAYER_NAME_MAX } from '../src/engine/GraphGameEngineCore.mjs';
import { handleAction } from '../src/server/OnlineRoomService.mjs';
import { RoomManager } from '../src/server/RoomManager.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const read = (f) => JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8'));
const list = read('data/characters.json').characters;
const newEngine = () => new GraphGameEngine(read('data/board_graph.json'), read('data/journey_cards.json'), {});

describe('Nhân vật quân cờ', () => {
  it('12 nhân vật: mã trong luật chơi khớp dữ liệu, đủ mô hình và chân dung', () => {
    assert.equal(list.length, 12);
    assert.deepEqual(list.map((c) => c.id), [...CHARACTER_IDS]);
    for (const c of list) {
      assert.ok(c.name && c.bio, c.id);
      assert.ok(fs.existsSync(path.join(ROOT, 'public/models/nhan_vat', c.file)), c.file);
      assert.ok(fs.existsSync(path.join(ROOT, 'public/assets/nhan_vat', `${c.id}.webp`)), c.id);
      if (c.group === 'lich_su') assert.ok(c.years && c.costume, `${c.id} thiếu năm sinh, mất hoặc căn cứ trang phục`);
    }
  });

  it('Không ai trùng nhân vật; bot nhường, người chơi giữ', () => {
    const e = newEngine();
    e.addPlayer('p1', 'An', { characterId: 'le_loi' });
    e.addPlayer('p2', 'Bình', { characterId: 'le_loi' });
    e.addPlayer('p3', 'Bot', { isBot: true });
    e.addPlayer('p4', 'Chi', { characterId: 'khong_co' });
    const of = (id) => e.getPlayer(id).characterId;
    assert.equal(of('p1'), 'le_loi');
    assert.equal(new Set(e.players.map((p) => p.characterId)).size, 4);
    assert.equal(e.setPlayerCharacter('p2', 'le_loi').ok, false);
    const botHad = of('p3');
    assert.equal(e.setPlayerCharacter('p2', botHad).ok, true);
    assert.equal(of('p2'), botHad);
    assert.equal(new Set(e.players.map((p) => p.characterId)).size, 4);
    assert.equal(e.setPlayerCharacter('p2', '../x').ok, false);
    assert.equal(CHARACTER_IDS[e.getStatePatch().players[0].char], 'le_loi');
    e.startGame();
    assert.equal(e.setPlayerCharacter('p1', 'quang_trung').ok, false);
  });

  it('Phòng online: chọn khi tạo, khi vào, đổi ở phòng chờ và còn nguyên sau khi lưu', async () => {
    const c = await handleAction({ event: 'room:create', payload: { name: 'An', characterId: 'quang_trung' } });
    assert.equal(CHARACTER_IDS[c.fullSync.statePatch.players[0].char], 'quang_trung');
    const j = await handleAction({ event: 'room:join', roomCode: c.roomCode, payload: { name: 'Bình', characterId: 'quang_trung' } });
    assert.equal(CHARACTER_IDS[j.fullSync.statePatch.players[1].char], 'co_gai');
    const s = await handleAction({ event: 'player:character', roomCode: c.roomCode, reconnectToken: j.reconnectToken, payload: { characterId: 'ba_trieu' } });
    assert.equal(s.ok, true);
    assert.deepEqual(s.statePatch.players.map((p) => CHARACTER_IDS[p.char]), ['quang_trung', 'ba_trieu']);
    const bad = await handleAction({ event: 'player:character', roomCode: c.roomCode, reconnectToken: j.reconnectToken, payload: { characterId: 'quang_trung' } });
    assert.equal(bad.ok, false);
  });

  it('Phòng WebSocket: tạo và vào phòng mang theo nhân vật đã chọn', () => {
    const rm = new RoomManager();
    const c = rm.createRoom('s1', 'An', {}, 'nguyen_trai');
    rm.joinRoom(c.roomCode, 's2', 'Bình', 'ngo_quyen');
    assert.deepEqual(rm.getRoom(c.roomCode).engine.players.map((p) => p.characterId), ['nguyen_trai', 'ngo_quyen']);
  });
});

describe('Đổi tên ở phòng chờ', () => {
  it('Trùng tên thì người vào sau được thêm số', () => {
    const e = newEngine();
    for (const [id, name] of [['p1', 'Người chơi 1'], ['p2', 'Người chơi 1'], ['p3', 'An'], ['p4', 'an']]) e.addPlayer(id, name);
    assert.deepEqual(e.players.map((p) => p.name), ['Người chơi 1', 'Người chơi 2', 'An', 'an 2']);
  });

  it('Chặn tên trống, tên trùng, mã HTML, tên quá dài và đổi khi ván đã chạy', () => {
    const e = newEngine();
    e.addPlayer('p1', 'An');
    e.addPlayer('p2', 'Bình');
    assert.equal(e.setPlayerName('p2', '   ').ok, false);
    assert.equal(e.setPlayerName('p2', { a: 1 }).ok, false);
    assert.equal(e.setPlayerName('p2', 'AN').ok, false);
    assert.equal(e.setPlayerName('p2', 'BÌNH').ok, true);
    assert.equal(e.setPlayerName('p2', '<img src=x>').name, 'img src=x');
    assert.equal(e.setPlayerName('p2', 'x'.repeat(50)).name.length, PLAYER_NAME_MAX);
    e.startGame();
    assert.equal(e.setPlayerName('p2', 'Chi').ok, false);
  });

  it('Phòng online: người vào sau đổi được tên mình, chủ phòng thấy tên mới', async () => {
    const c = await handleAction({ event: 'room:create', payload: { name: 'Người chơi 1' } });
    const j = await handleAction({ event: 'room:join', roomCode: c.roomCode, payload: { name: 'Người chơi 1' } });
    const r = await handleAction({ event: 'player:rename', roomCode: c.roomCode, reconnectToken: j.reconnectToken, payload: { name: 'Lan' } });
    assert.equal(r.ok, true);
    const host = await handleAction({ event: 'room:reconnect', roomCode: c.roomCode, reconnectToken: c.reconnectToken });
    assert.deepEqual(host.fullSync.statePatch.players.map((p) => p.name), ['Người chơi 1', 'Lan']);
    const noToken = await handleAction({ event: 'player:rename', roomCode: c.roomCode, payload: { name: 'X' } });
    assert.equal(noToken.ok, false);
  });
});

describe('Động tác nhân vật lịch sử', () => {
  it('mừng bằng cúi chào, không nhảy', () => {
    for (const c of list.filter((x) => x.group === 'lich_su')) assert.equal(c.cheer, 'salute', c.id);
    assert.match(fs.readFileSync(path.join(ROOT, 'public/app/characters3d.js'), 'utf8'), /cheer === 'salute'/);
  });
});
