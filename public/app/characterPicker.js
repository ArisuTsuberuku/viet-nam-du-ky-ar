/**
 * characterPicker.js — Bảng chọn nhân vật quân cờ ở sảnh (12 người, khai trong data/characters.json).
 *
 * Một bảng dùng cho cả lúc chưa vào phòng (nhớ lựa chọn trong máy) và lúc ở phòng chờ (gửi lên máy chủ).
 * Máy chủ giữ luật: mỗi nhân vật chỉ một người dùng, bot đang giữ thì nhường.
 */
import { fetchBody } from './netRetry.js?v=1';

const STORE_KEY = 'vndk_character';
const VER = 'v=65';

export const portraitUrl = (id) => `./assets/nhan_vat/${id}.webp?${VER}`;

const el = (tag, cls, text) => {
  const n = document.createElement(tag);
  if (cls) n.className = cls;
  if (text != null) n.textContent = text;
  return n;
};

export class CharacterPicker {
  /** root: phần tử chứa; onPick(id): gọi khi người chơi bấm chọn trong phòng chờ. */
  constructor(root, { onPick = () => {}, colors = () => [] } = {}) {
    this.root = root;
    this.onPick = onPick;
    this.colors = colors;
    this.list = [];
    this.selected = null;
    this.room = null; // { players, myId, shared } khi ở phòng chờ
    this.open = window.matchMedia('(min-width: 700px) and (min-height: 700px)').matches;
  }

  async load() {
    this.list = (await fetchBody(`./data/characters.json?${VER}`, 'json')).characters || [];
    let saved = null;
    try { saved = localStorage.getItem(STORE_KEY); } catch { /* trình duyệt chặn lưu trữ */ }
    this.selected = this.list.some((c) => c.id === saved) ? saved : this.list[0]?.id;
    this._build();
  }

  /** Mã nhân vật của một người chơi: máy chủ gửi số thứ tự `char` cho gọn. */
  idOf(player) {
    return this.list[player?.char]?.id || null;
  }

  _build() {
    this.root.replaceChildren();
    if (!this.list.length) return;
    const card = el('div', 'nv-card');
    this.big = el('img', 'nv-big');
    this.big.width = this.big.height = 256;
    const info = el('div', 'nv-info');
    this.name = el('div', 'nv-name');
    this.bio = el('div', 'nv-bio');
    this.costume = el('div', 'nv-costume');
    info.append(this.name, this.bio, this.costume);
    this.toggle = el('button', 'mini-btn nv-toggle');
    this.toggle.type = 'button';
    this.toggle.setAttribute('aria-controls', 'nv-grid');
    this.toggle.onclick = () => { this.open = !this.open; this._sync(); };
    card.append(this.big, info, this.toggle);

    this.grid = el('div', 'nv-grid');
    this.grid.id = 'nv-grid';
    this.grid.setAttribute('role', 'radiogroup');
    this.grid.setAttribute('aria-label', 'Chọn nhân vật');
    this.tiles = new Map();
    for (const c of this.list) {
      const b = el('button', 'nv-tile');
      b.type = 'button';
      b.dataset.character = c.id;
      b.setAttribute('role', 'radio');
      const img = el('img');
      img.src = portraitUrl(c.id);
      img.alt = '';
      img.width = img.height = 256;
      img.decoding = 'async';
      const tag = el('span', 'nv-tag');
      b.append(img, el('span', 'nv-tile-name', c.name), tag);
      b.onclick = () => this._pick(c.id);
      this.grid.append(b);
      this.tiles.set(c.id, { b, tag });
    }
    this.root.append(card, this.grid);
    this._sync();
  }

  _pick(id) {
    if (id === this.selected) return;
    if (this.room) {
      this.onPick(id);
      return;
    }
    this._remember(id);
    this._sync();
  }

  _remember(id) {
    this.selected = id;
    try { localStorage.setItem(STORE_KEY, id); } catch { /* bỏ qua */ }
  }

  /** Ở phòng chờ: theo đúng danh sách người chơi máy chủ gửi về. room = null khi về lại sảnh. */
  setRoom(room) {
    this.room = room;
    const mine = room && this.idOf(room.players.find((p) => p.id === room.myId));
    if (mine && mine !== this.selected) {
      // Chung một máy thì đang chọn hộ nhiều người, không ghi đè nhân vật quen dùng của chủ máy.
      if (room.shared) this.selected = mine;
      else this._remember(mine);
    }
    this._sync();
  }

  _sync() {
    if (!this.tiles) return;
    const c = this.list.find((x) => x.id === this.selected) || this.list[0];
    if (this.big.dataset.id !== c.id) {
      this.big.dataset.id = c.id;
      this.big.src = portraitUrl(c.id);
      this.big.alt = c.name;
    }
    this.name.textContent = c.years ? `${c.name} (${c.years})` : c.name;
    this.bio.textContent = c.bio || '';
    this.costume.textContent = c.costume || '';
    this.costume.hidden = !c.costume;
    this.toggle.textContent = this.open ? 'Thu gọn' : 'Đổi nhân vật';
    this.toggle.setAttribute('aria-expanded', String(this.open));
    this.grid.hidden = !this.open;
    const colors = this.colors();
    for (const [id, { b, tag }] of this.tiles) {
      const i = this.room ? this.room.players.findIndex((p) => this.idOf(p) === id) : -1;
      const p = this.room?.players[i];
      const other = p && p.id !== this.room.myId;
      const on = id === c.id;
      b.classList.toggle('is-on', on);
      b.setAttribute('aria-checked', String(on));
      b.disabled = Boolean(other && !p.isBot);
      tag.hidden = !other;
      if (other) {
        tag.textContent = p.name;
        tag.style.background = colors[i % 4] || '#888';
      }
    }
  }
}
