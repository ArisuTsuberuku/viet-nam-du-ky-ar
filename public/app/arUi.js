/**
 * arUi.js — Phần bấm của chế độ chơi trên bàn in: nút ở sảnh, mục trong Cài đặt, thanh trạng thái và bảng công tắc.
 * Phần 3D và camera (arMode.js) chỉ tải khi người chơi bật.
 */
const WANT_KEY = 'vndk-choi-ar-bat';
const TEXT = {
  search: 'Hướng camera vào bàn in, thấy ít nhất hai ô vuông đen trắng',
  lost: 'Chưa thấy bàn in, đang tạm dùng bàn 3D',
  live: 'Đang chơi trên bàn in'
};

export class ArUi {
  constructor({ getScene, toast }) {
    this.getScene = getScene;
    this.toast = toast;
    this.mode = null;
    this.wanted = new URLSearchParams(location.search).has('ban-in');
    try { this.wanted ||= sessionStorage.getItem(WANT_KEY) === '1'; } catch { /* bị chặn bộ nhớ thì bật tay */ }
    this.lobbyBtn = document.getElementById('btn-ar-lobby');
    this.menuBtn = document.getElementById('btn-ar');
    this.lobbyBtn.onclick = () => this._want(!this.wanted);
    this.menuBtn.onclick = () => (this.mode?.on ? this.stop() : this.start());
    this._buildDock();
    this._want(this.wanted);
  }

  _want(on) {
    this.wanted = on;
    try { sessionStorage.setItem(WANT_KEY, on ? '1' : '0'); } catch { /* không lưu được cũng không sao */ }
    this.lobbyBtn.setAttribute('aria-pressed', String(on));
    this._paint();
  }

  _paint() {
    const on = Boolean(this.mode?.on);
    this.menuBtn.classList.toggle('is-on', on);
    this.menuBtn.textContent = `📷 Chơi trên bàn in (AR): ${on ? 'BẬT' : 'TẮT'}`;
  }

  _buildDock() {
    this.dock = Object.assign(document.createElement('section'), { className: 'ar-dock hidden' });
    this.dock.setAttribute('aria-label', 'Chơi trên bàn in');
    this.dock.innerHTML = `
      <div class="ar-bar">
        <span class="ar-text" role="status"></span>
        <button type="button" class="ar-btn" data-ar="options" aria-expanded="false">Tuỳ chọn</button>
        <button type="button" class="ar-btn" data-ar="stop">Tắt AR</button>
      </div>
      <div class="ar-options hidden"></div>
      <div class="ar-peek is-tiny" aria-hidden="true"></div>`;
    this.text = this.dock.querySelector('.ar-text');
    this.options = this.dock.querySelector('.ar-options');
    this.peek = this.dock.querySelector('.ar-peek');
    const opener = this.dock.querySelector('[data-ar="options"]');
    opener.onclick = () => opener.setAttribute('aria-expanded', String(!this.options.classList.toggle('hidden')));
    this.dock.querySelector('[data-ar="stop"]').onclick = () => this.stop();
    document.body.append(this.dock);
  }

  _status(kind, video) {
    this.dock.classList.toggle('hidden', kind === 'off');
    document.body.classList.toggle('ar-on', kind !== 'off');
    document.body.classList.toggle('ar-live', kind === 'live');
    this.text.textContent = TEXT[kind] || '';
    clearTimeout(this._quiet);
    if (kind === 'live') this._quiet = setTimeout(() => { this.text.textContent = ''; }, 3000); // khỏi che bàn
    // Chưa thấy bàn thì hiện khung camera nhỏ để người chơi ngắm lại
    const aiming = kind === 'search' || kind === 'lost';
    this.peek.classList.toggle('is-tiny', !aiming);
    if (video && video.parentElement !== this.peek) { video.className = ''; this.peek.replaceChildren(video); }
    video?.play().catch(() => {});
  }

  /** Vào ván mà người chơi đã chọn bàn in từ sảnh. */
  async startIfWanted() { if (this.wanted) await this.start(); }

  async start() {
    if (this.starting || this.mode?.on) return;
    this.starting = true;
    this.menuBtn.disabled = true;
    try {
      const { ArMode, AR_SWITCHES } = await import('./arMode.js?v=3');
      if (!this.mode) {
        this.mode = new ArMode(this.getScene(), { onStatus: (kind, video) => this._status(kind, video), onStop: (why) => why && this.toast(why) });
        this.options.replaceChildren(...AR_SWITCHES.map(([key, name]) => {
          const label = document.createElement('label');
          const input = Object.assign(document.createElement('input'), { type: 'checkbox', checked: this.mode.setting[key] });
          input.onchange = () => this.mode.set(key, input.checked);
          label.append(input, name);
          return label;
        }));
      }
      const error = await this.mode.start();
      this._want(!error);
      if (error) this.toast(error);
    } catch {
      this.toast('Chưa tải được phần chơi trên bàn in. Kiểm tra mạng rồi bật lại trong Cài đặt.');
    } finally {
      this.starting = false;
      this.menuBtn.disabled = false;
      this._paint();
    }
  }

  stop() {
    this.mode?.stop();
    this._want(false);
  }
}
