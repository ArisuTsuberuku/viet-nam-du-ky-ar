/**
 * stageTour.js — Tự luân phiên công trình cấp 1, 2, 3 trong khung 3D của thẻ đất.
 * Mỗi lần mở thẻ bắt đầu từ một cấp khác nhau, xem đủ lâu thì sang cấp kế tiếp.
 * Người chơi bấm chọn hoặc chạm vào khối là dừng hẳn cho tới lần mở thẻ sau.
 */
export const DWELL_MS = 4500;
const RETRY_MS = 600;

export class StageTour {
  /**
   * @param {object} o
   * @param {(stage: number) => Promise<void>} o.show hiện một cấp, xong khi khối đã hiện
   * @param {(stage: number) => Promise<unknown>} o.preload nạp sẵn cấp kế tiếp để lúc chuyển không phải chờ
   * @param {() => 'run'|'wait'|'closed'} o.status thẻ đang xem được, đang bị che, hay đã đóng
   */
  constructor({ show, preload, status, setTimer = (f, ms) => setTimeout(f, ms), clearTimer = (t) => clearTimeout(t) }) {
    Object.assign(this, { show, preload, status, setTimer, clearTimer });
    this.opened = 0;
    this.run = 0;
    this.count = 0;
    this.stage = 0;
    this.active = false;
    this.timer = null;
  }

  /** Mở thẻ mới có `count` công trình. `auto = false` thì chỉ đổi cấp mở đầu, không tự chuyển. */
  async open(count, { auto = true } = {}) {
    this.stop();
    const run = this.run;
    this.count = count;
    this.stage = count ? (this.opened++ % count) + 1 : 0;
    this.active = auto && count > 1;
    await this.show(this.stage);
    if (run === this.run) this._plan(DWELL_MS);
  }

  /** Người chơi đã tự chọn: không tự nhảy nữa. */
  stop() {
    this.run++;
    this.active = false;
    this._clear();
  }

  /** Thẻ đóng rồi hiện lại đúng ô cũ thì đi tiếp. */
  resume() {
    if (this.active && !this.timer && this.paused) this._plan(DWELL_MS);
  }

  _clear() {
    if (this.timer) this.clearTimer(this.timer);
    this.timer = null;
    this.paused = false;
  }

  _plan(ms) {
    if (!this.active) return;
    this._clear();
    const run = this.run;
    const next = (this.stage % this.count) + 1;
    const ready = Promise.resolve(this.preload(next)).catch(() => null);
    this.timer = this.setTimer(async () => {
      await ready;
      if (run !== this.run) return;
      this.timer = null;
      const status = this.status();
      if (status === 'closed') { this.paused = true; return; }
      if (status === 'wait') { this._plan(RETRY_MS); return; }
      this.stage = next;
      await this.show(next);
      if (run === this.run) this._plan(DWELL_MS);
    }, ms);
  }
}
