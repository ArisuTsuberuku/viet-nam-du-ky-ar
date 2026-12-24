/** textureRetry.js — Nạp ảnh vân, đứt mạng thì tự tải lại (xem netRetry.js). */
import { ImageLoader, Texture, TextureLoader } from 'three';
import { withRetry } from './netRetry.js?v=1';

/** TextureLoader tự tải lại ảnh khi đứt mạng. Dùng y như TextureLoader. */
export class RetryTextureLoader extends TextureLoader {
  load(url, onLoad, onProgress, onError) {
    const texture = new Texture();
    const loader = new ImageLoader(this.manager);
    loader.setPriority(this.priority);
    loader.setCache(this.cache);
    loader.setCrossOrigin(this.crossOrigin);
    loader.setPath(this.path);
    withRetry(() => new Promise((done, fail) => { loader.load(url, done, onProgress, fail); })).then((image) => {
      texture.image = image;
      texture.needsUpdate = true;
      onLoad?.(texture);
    }, (e) => {
      console.warn('Không tải được ảnh', url);
      onError?.(e);
    });
    return texture;
  }
}
