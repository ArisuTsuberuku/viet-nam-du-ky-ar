/* markerWorker.js — Tìm mốc AR trong khung hình, chạy ở luồng riêng để hình không giật.
 * Dò ô vuông và đọc mã bằng js-aruco2 (MIT); phần chỉnh góc dưới mức pixel là của dự án. */
/* global importScripts, CV, AR */
if (typeof importScripts === 'function') importScripts('./vendor/js-aruco2/cv.js', './vendor/js-aruco2/aruco.js');

(function (root) {
  let detector = null;

  function setup(spec) {
    AR.DICTIONARIES.BAN_IN = { nBits: spec.gridBits * spec.gridBits, tau: spec.minHamming, codeList: spec.items.map((m) => parseInt(m.code, 16)) };
    detector = new AR.Detector({ dictionaryName: 'BAN_IN', maxHammingDistance: spec.maxCorrectedBits + 1 });
    detector.ids = spec.items.map((m) => m.id);
  }

  const sample = (g, w, h, x, y) => {
    if (x < 0 || y < 0 || x >= w - 1 || y >= h - 1) return -1;
    const x0 = x | 0;
    const y0 = y | 0;
    const fx = x - x0;
    const fy = y - y0;
    const i = y0 * w + x0;
    return (g[i] * (1 - fx) + g[i + 1] * fx) * (1 - fy) + (g[i + w] * (1 - fx) + g[i + w + 1] * fx) * fy;
  };

  /** Khớp lại bốn cạnh theo chỗ đổi sáng mạnh nhất rồi lấy giao điểm làm góc. */
  function refine(g, w, h, c) {
    const L = [];
    for (let e = 0; e < 4; e++) {
      const a = c[e];
      const b = c[(e + 1) % 4];
      const dx = b[0] - a[0];
      const dy = b[1] - a[1];
      const len = Math.hypot(dx, dy);
      if (len < 8) return c;
      const nx = dy / len; // Hướng ra ngoài ô (góc đi theo chiều kim đồng hồ trên ảnh)
      const ny = -dx / len;
      const reach = Math.min(4, Math.max(2, len * 0.09));
      const pts = [];
      const count = Math.min(40, Math.max(8, Math.floor(len / 2)));
      for (let i = 0; i < count; i++) {
        const t = 0.1 + (0.8 * i) / (count - 1);
        const px = a[0] + dx * t;
        const py = a[1] + dy * t;
        let sw = 0;
        let ss = 0;
        for (let s = -reach; s <= reach; s += 0.5) {
          const p = sample(g, w, h, px + nx * (s + 0.75), py + ny * (s + 0.75));
          const q = sample(g, w, h, px + nx * (s - 0.75), py + ny * (s - 0.75));
          if (p < 0 || q < 0) continue;
          const d = p - q; // Ngoài trắng, trong đen
          if (d > 6) { sw += d * d; ss += d * d * s; }
        }
        if (sw > 0) pts.push([px + (nx * ss) / sw, py + (ny * ss) / sw, 1]);
      }
      if (pts.length < 6) return c;
      let line = null;
      for (let it = 0; it < 3; it++) {
        let W = 0; let mx = 0; let my = 0;
        for (const p of pts) { W += p[2]; mx += p[0] * p[2]; my += p[1] * p[2]; }
        mx /= W; my /= W;
        let xx = 0; let xy = 0; let yy = 0;
        for (const p of pts) { const ux = p[0] - mx; const uy = p[1] - my; xx += ux * ux * p[2]; xy += ux * uy * p[2]; yy += uy * uy * p[2]; }
        const th = 0.5 * Math.atan2(2 * xy, xx - yy);
        line = [-Math.sin(th), Math.cos(th), Math.sin(th) * mx - Math.cos(th) * my];
        for (const p of pts) { const r = Math.abs(line[0] * p[0] + line[1] * p[1] + line[2]); p[2] = r < 0.35 ? 1 : (0.35 / r) ** 2; }
      }
      L.push(line);
    }
    const out = [];
    for (let i = 0; i < 4; i++) {
      const p = L[(i + 3) % 4];
      const q = L[i];
      const det = p[0] * q[1] - q[0] * p[1];
      if (Math.abs(det) < 0.05) return c;
      const x = (p[1] * q[2] - q[1] * p[2]) / det;
      const y = (q[0] * p[2] - p[0] * q[2]) / det;
      if (Math.hypot(x - c[i][0], y - c[i][1]) > 6) return c;
      out.push([x, y]);
    }
    return out;
  }

  /** Các mức ngưỡng thử lần lượt: [bán kính lấy trung bình, độ chênh]. Ảnh tối hoặc mờ cần cửa sổ rộng hơn. */
  const PASSES = [[3, 7], [7, 5], [2, 4]];

  function scan(image) {
    const D = detector;
    const best = new Map();
    CV.grayscale(image, D.grey);
    for (const [radius, threshold] of PASSES) {
      CV.adaptiveThreshold(D.grey, D.thres, radius, threshold);
      const contours = CV.findContours(D.thres, D.binary);
      let c = D.findCandidates(contours, Math.max(28, image.width * 0.03), 0.05, 7);
      c = D.notTooNear(D.clockwiseCorners(c), 6);
      for (const m of D.findMarkers(D.grey, c, 48)) {
        const old = best.get(m.id);
        if (!old || m.hammingDistance < old.hammingDistance) best.set(m.id, m);
      }
      if (best.size >= 4) break;
    }
    return [...best.values()];
  }

  /** Dò ở cỡ thu nhỏ cho nhanh, chỉnh góc trên ảnh đủ nét. scale = cỡ ảnh gốc / cỡ ảnh dò. */
  function detect(image, full) {
    const found = scan(image);
    const g = full ? full.gray : detector.grey.data;
    const w = full ? full.width : image.width;
    const h = full ? full.height : image.height;
    const k = w / image.width;
    return found.map((m) => ({ id: detector.ids[m.id], distance: m.hammingDistance, corners: refine(g, w, h, m.corners.map((p) => [p.x * k + (k - 1) / 2, p.y * k + (k - 1) / 2])) }));
  }

  root.MarkerFinder = { setup, detect };

  if (typeof importScripts === 'function') {
    root.onmessage = (e) => {
      const d = e.data;
      if (d.type === 'setup') { setup(d.markers); root.postMessage({ type: 'ready' }); return; }
      const t0 = performance.now();
      const markers = detect({ width: d.width, height: d.height, data: new Uint8ClampedArray(d.buffer) });
      root.postMessage({ type: 'markers', markers, width: d.width, height: d.height, frame: d.frame, ms: performance.now() - t0, buffer: d.buffer }, [d.buffer]);
    };
  }
}(typeof self !== 'undefined' ? self : this));
