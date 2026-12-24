/**
 * modelLoader.js — Bộ nạp khối 3D cho gói web.
 * Đọc được cả tệp .glb gốc (chạy trên máy) lẫn tệp đã nén Meshopt do tools/build_gh_pages.mjs đóng gói,
 * dùng chung ảnh vân giữa các khối, và quyết định máy nào nên dùng bản nhẹ.
 */
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { withRetry } from './netRetry.js?v=1';

export { prefersLiteModels, textureLimits } from './deviceTier.js?v=64';

/** Số nhỏ tải trước. Ô chức năng cộng thêm khoảng cách tới quân cờ gần nhất chia 100. */
export const LOAD_PRIORITY = { board: 0, landmark: 1, prefetch: 2, special: 3, room: 3.08 };

const sharedImages = new Map();

/** Ảnh vân nằm ngoài tệp .glb (gạch, ngói, lá, đá...) chỉ tải và đưa lên GPU một lần cho mọi khối. */
function sharedImagePlugin(parser) {
  const loadOwn = parser.loadImageSource.bind(parser);
  parser.loadImageSource = (index, loader) => {
    const uri = parser.json.images?.[index]?.uri;
    if (!uri || uri.startsWith('data:')) return loadOwn(index, loader);
    const url = new URL(uri, new URL(parser.options.path || './', document.baseURI)).href;
    if (!sharedImages.has(url)) {
      const p = withRetry((lan) => {
        // Bộ đọc của three.js giữ cả kết quả hỏng, phải bỏ đi thì lần sau mới tải thật
        if (lan > 1) delete parser.sourceCache[index];
        return loadOwn(index, loader);
      }).then((tex) => {
        // Mỗi lần nhân bản, three.js tăng số phiên bản của ảnh và sẽ đẩy lại ảnh lên GPU; ảnh này không đổi nên khoá lại
        Object.defineProperty(tex.source, 'version', { get: () => 1, set() {} });
        return tex;
      });
      p.catch(() => sharedImages.delete(url));
      sharedImages.set(url, p);
    }
    return sharedImages.get(url).then((tex) => tex.clone());
  };
  return { name: 'VNDK_shared_images' };
}

export function createGltfLoader() {
  const loader = new GLTFLoader();
  loader.setMeshoptDecoder(MeshoptDecoder);
  loader.register(sharedImagePlugin);
  return loader;
}
