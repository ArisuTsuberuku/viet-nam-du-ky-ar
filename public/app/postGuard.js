/**
 * postGuard.js — Lưới an toàn cho khâu hậu kỳ (quầng sáng và chỉnh màu).
 *
 * Trên card đồ hoạ thật, chỉ cần MỘT điểm ảnh mang giá trị NaN hoặc vô cực là quầng sáng nhân nó
 * thành mảng hơn hai nghìn điểm ảnh, che trắng cả bàn chơi (lỗi ngày 24/12/2026 khi mua ô đất).
 * Hai chốt chặn: không cho điểm hỏng lọt vào quầng sáng, và thay điểm hỏng bằng điểm lành bên cạnh.
 * Kiểm bằng bit số mũ vì isnan() và phép so sánh có thể bị trình dịch shader lược bỏ.
 *
 * Bắt buộc ghi rõ `highp` cho số nguyên: trong shader mảnh của WebGL 2, số nguyên mặc định là mediump.
 * Máy tính bỏ qua điều đó, còn điện thoại và máy tính bảng cắt còn 16 bit thật, khi ấy 0x7f800000 thành 0,
 * điểm nào cũng bị coi là hỏng và cả khung hình 3D đen kịt (lỗi ngày 24/12/2026 trên Android).
 */
import * as THREE from 'three';

export const IS_BAD = /* glsl */ `
precision highp int;
bool vnBad(highp vec4 c){ highp uvec4 b = floatBitsToUint(c) & uvec4(0x7f800000u); return any(equal(b, uvec4(0x7f800000u))) || any(greaterThan(abs(c), vec4(3.0e4))); }
`;
const MAX_HDR = '32.0';

function swap(source, from, to) {
  if (!source.includes(from)) throw new Error(`postGuard: không thấy đoạn "${from.slice(0, 40)}" trong shader của three`);
  return source.replace(from, to);
}

export function guardBloom(bloomPass) {
  const m = bloomPass.materialHighPassFilter;
  m.fragmentShader = swap(
    swap(m.fragmentShader, 'void main() {', `${IS_BAD}\nvoid main() {`),
    'vec4 texel = texture2D( tDiffuse, vUv );',
    `vec4 texel = texture2D( tDiffuse, vUv ); texel = vnBad(texel) ? vec4(0., 0., 0., 1.) : clamp(texel, 0., ${MAX_HDR});`
  );
  m.needsUpdate = true;
}

export function guardOutput(outputPass) {
  const m = outputPass.material;
  m.glslVersion = THREE.GLSL3;
  m.vertexShader = m.vertexShader.replace(/\battribute\b/g, 'in').replace(/\bvarying\b/g, 'out');
  let f = m.fragmentShader.replace(/\bvarying\b/g, 'in').replace(/\bgl_FragColor\b/g, 'vnColor').replace(/\btexture2D\b/g, 'texture');
  f = swap(f, 'void main() {', `out vec4 vnColor;\n${IS_BAD}\nvoid main() {`);
  f = swap(f, 'vnColor = texture( tDiffuse, vUv );', `vnColor = texture( tDiffuse, vUv );
			if (vnBad(vnColor)) {
				vec2 px = 1.5 / vec2(textureSize(tDiffuse, 0)); vec4 sum = vec4(0.);
				for (int i = 0; i < 8; i++) {
					float a = float(i) * 0.7853982;
					vec4 s = texture( tDiffuse, vUv + vec2(cos(a), sin(a)) * px * (1. + float(i & 1)) );
					if (!vnBad(s)) sum += vec4(s.rgb, 1.);
				}
				vnColor = vec4(sum.a > 0. ? sum.rgb / sum.a : vec3(0.), 1.);
			}`);
  m.fragmentShader = f;
  m.needsUpdate = true;
}

/**
 * Người gác màn hình: thỉnh thoảng đọc một dải điểm ảnh vừa vẽ. Nếu cả dải đen kịt hoặc trắng xoá mà vẽ thẳng
 * (không qua hậu kỳ) lại ra hình bình thường thì bỏ hẳn hậu kỳ trên máy đó, để người chơi luôn thấy bàn cờ.
 */
export class ScreenWatch {
  constructor(renderer) {
    this.renderer = renderer;
    this.gl = renderer.getContext();
    this.t = 0;
    this.next = 1.2;
    this.checks = 0;
  }

  /** 'den' | 'trang' | 'ok' cho dải ngang ở 45% và 62% chiều cao khung vẽ. */
  look() {
    const { gl } = this;
    const w = gl.drawingBufferWidth, h = gl.drawingBufferHeight;
    if (!w || !h || gl.isContextLost()) return 'ok';
    if (!this.buf || this.buf.length !== w * 4) this.buf = new Uint8Array(w * 4);
    this.renderer.setRenderTarget(null);
    let lo = 255, hi = 0;
    for (const k of [0.45, 0.62]) {
      gl.readPixels(0, Math.floor(h * k), w, 1, gl.RGBA, gl.UNSIGNED_BYTE, this.buf);
      for (let i = 0; i < this.buf.length; i += 16) {
        const v = (this.buf[i] + this.buf[i + 1] + this.buf[i + 2]) / 3;
        if (v < lo) lo = v;
        if (v > hi) hi = v;
      }
    }
    return hi < 4 ? 'den' : lo > 251 ? 'trang' : 'ok';
  }

  /** Gọi ngay sau khi hậu kỳ vẽ xong. Trả về true khi cần bỏ hậu kỳ. `direct` vẽ thẳng một khung để đối chứng. */
  step(dt, direct) {
    this.t += dt;
    if (this.t < this.next) return false;
    this.checks += 1;
    this.next = this.t + (this.checks < 4 ? 2.5 : 25);
    const seen = this.look();
    if (seen === 'ok') return false;
    direct();
    return this.look() === 'ok';
  }
}
