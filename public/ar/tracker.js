/** tracker.js — Mở camera sau, dò mốc bàn in ở luồng riêng và cho biết bàn đang nằm đâu so với camera.
 *  Hình camera chỉ nằm trong bộ nhớ của trình duyệt, không gửi và không lưu ở đâu. */
import { estimateBoardPose, PoseFilter } from './boardPose.js';

const LOST_MS = 1200; // mất dấu quá mức này mới coi là không thấy bàn
const GAP_MS = 45; // nghỉ giữa hai lần dò, chừa sức máy cho hình 3D

export const CAMERA_ERROR = {
  NotAllowedError: 'Trình duyệt chưa được phép dùng camera. Mở phần cài đặt của trang này, cho phép Camera rồi bật lại.',
  NotFoundError: 'Máy này không có camera. Bạn vẫn chơi được trên bàn 3D.',
  NotReadableError: 'Ứng dụng khác đang dùng camera. Đóng ứng dụng đó rồi bật lại.'
};

export class BoardTracker {
  constructor(spec, { onEnd = () => {}, onFail = () => {} } = {}) {
    this.spec = spec;
    this.onEnd = onEnd;
    this.onFail = onFail;
    this.video = Object.assign(document.createElement('video'), { muted: true, playsInline: true });
    this.video.setAttribute('playsinline', '');
    this.filter = new PoseFilter();
    this.canvas = document.createElement('canvas');
    this.g = this.canvas.getContext('2d', { willReadFrequently: true });
    this.pose = null;
    this.seenAt = -Infinity;
    this.hits = 0; // số lần thấy bàn liền nhau
    this.focal = null;
    this.wide = 960;
  }

  async open() {
    if (!navigator.mediaDevices?.getUserMedia) throw Object.assign(new Error('Không có camera'), { name: 'Unsupported' });
    const stream = await navigator.mediaDevices.getUserMedia({ audio: false, video: { facingMode: { ideal: 'environment' }, width: { ideal: 1280 }, height: { ideal: 720 } } });
    this.stream = stream;
    const [track] = stream.getVideoTracks();
    track.applyConstraints({ advanced: [{ focusMode: 'continuous' }] }).catch(() => {});
    track.addEventListener('ended', () => this.onEnd());
    this.video.srcObject = stream;
    // Safari chỉ chạy hình khi thẻ video nằm trong trang và còn hiện, dù rất nhỏ
    if (!this.video.isConnected) { this.video.className = 'ar-film'; document.body.append(this.video); }
    await this.video.play();
    this.worker = new Worker(new URL('./markerWorker.js', import.meta.url));
    this.worker.onmessage = ({ data }) => { if (data.type === 'markers') this._onMarkers(data); };
    this.worker.onerror = () => this.onFail();
    this.worker.postMessage({ type: 'setup', markers: this.spec.markers });
  }

  close() {
    this.stream?.getTracks().forEach((t) => t.stop());
    this.video.srcObject = null;
    this.video.remove();
    this.worker?.terminate();
    this.stream = this.worker = this.pose = null;
    this.busy = false;
    this.hits = 0;
  }

  /** Đang thấy bàn: cần hai lần liền để không nhảy cảnh vì một lần nhận nhầm. */
  sees(now) { return Boolean(this.pose) && this.hits >= 2 && now - this.seenAt < LOST_MS; }

  step(now) {
    const v = this.video;
    if (this.busy || !this.worker || v.readyState < 2 || !v.videoWidth || now - (this.sentAt || 0) < GAP_MS) return;
    this.sentAt = now;
    const k = Math.min(1, this.wide / Math.max(v.videoWidth, v.videoHeight));
    const w = Math.round(v.videoWidth * k);
    const h = Math.round(v.videoHeight * k);
    if (this.canvas.width !== w || this.canvas.height !== h) { this.canvas.width = w; this.canvas.height = h; }
    this.g.drawImage(v, 0, 0, w, h);
    const { data } = this.g.getImageData(0, 0, w, h);
    this.busy = true;
    this.worker.postMessage({ type: 'frame', width: w, height: h, buffer: data.buffer }, [data.buffer]);
  }

  _onMarkers({ markers, width, height }) {
    this.busy = false;
    // Thấy ít mốc thì lần sau dò trên ảnh nét hơn, thấy đủ thì quay về cỡ nhỏ cho nhanh
    this.wide = markers.length < 3 ? 1280 : 960;
    const long = Math.max(width, height);
    const raw = estimateBoardPose(markers, this.spec.markers.items, { width, height, focal: this.focal && this.focal * long });
    if (!raw) return;
    if (raw.focalEstimate) { // Tiêu cự camera ước lượng dần qua nhiều khung hình
      const f = raw.focalEstimate / long;
      this.focal = this.focal ? this.focal + (f - this.focal) * 0.06 : 0.5 * f + 0.5 * 0.85;
    }
    const now = performance.now();
    if (now - this.seenAt > LOST_MS) { this.filter.reset(); this.hits = 0; }
    this.seenAt = now;
    this.hits++;
    this.pose = { ...this.filter.push(raw, now), K: raw.K, width, height };
  }

  /** Tiêu cự và tâm ảnh theo khung nhìn rộng w, cao h (hình camera phủ kín khung, cắt bớt mép). */
  intrinsics(w, h) {
    const p = this.pose;
    const s = Math.max(w / p.width, h / p.height);
    return { f: p.K.f * s, cx: p.K.cx * s + (w - p.width * s) / 2, cy: p.K.cy * s + (h - p.height * s) / 2 };
  }
}
