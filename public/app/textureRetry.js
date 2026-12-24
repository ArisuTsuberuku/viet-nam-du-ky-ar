/** textureRetry.js — Nạp ảnh vân, đứt mạng thì tự tải lại (xem netRetry.js). */
import { ImageLoader, Texture, TextureLoader } from 'three';
import { withRetry } from './netRetry.js?v=1';

/** TextureLoader tự tải lại ảnh khi đứt mạng. Dùng y như TextureLoader. */
const loading = new Set();

/** Xong khi không còn ảnh vân nào đang tải (kể cả ảnh được gọi thêm trong lúc đợi); ảnh hỏng hẳn cũng tính là xong. */
export async function imagesSettled() {
  while (loading.size) await Promise.all(loading);
}

export class RetryTextureLoader extends TextureLoader {
  load(url, onLoad, onProgress, onError) {
    const texture = new Texture();
    const loader = new ImageLoader(this.manager);
    loader.setPriority(this.priority);
    loader.setCache(this.cache);
    loader.setCrossOrigin(this.crossOrigin);
    loader.setPath(this.path);
    const job = withRetry(() => new Promise((done, fail) => { loader.load(url, done, onProgress, fail); })).then((image) => {
      texture.image = image;
      texture.needsUpdate = true;
      onLoad?.(texture);
    }, (e) => {
      console.warn('Không tải được ảnh', url);
      onError?.(e);
    }).finally(() => loading.delete(job));
    loading.add(job);
    return texture;
  }
}
