/**
 * postGuard.js — Lưới an toàn cho khâu hậu kỳ (quầng sáng và chỉnh màu).
 *
 * Trên card đồ hoạ thật, chỉ cần MỘT điểm ảnh mang giá trị NaN hoặc vô cực là quầng sáng nhân nó
 * thành mảng hơn hai nghìn điểm ảnh, che trắng cả bàn chơi (lỗi ngày 24/12/2026 khi mua ô đất).
 * Hai chốt chặn: không cho điểm hỏng lọt vào quầng sáng, và thay điểm hỏng bằng điểm lành bên cạnh.
 * Kiểm bằng bit số mũ vì isnan() và phép so sánh có thể bị trình dịch shader lược bỏ.
 */
import * as THREE from 'three';

const IS_BAD = /* glsl */ `
bool vnBad(vec4 c){ uvec4 b = floatBitsToUint(c) & uvec4(0x7f800000u); return any(equal(b, uvec4(0x7f800000u))) || any(greaterThan(abs(c), vec4(3.0e4))); }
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
