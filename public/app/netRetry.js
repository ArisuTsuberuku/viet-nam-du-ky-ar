/**
 * netRetry.js — Mạng lớp học hay chập chờn: tệp nào tải hỏng thì tự tải lại vài lần, mỗi lần đợi lâu gấp đôi.
 * Không có phần này, một ảnh rớt giữa chừng làm cả vòng ô đất đen suốt ván.
 */
const TRIES = 4;
const FIRST_WAIT = 700;
const sleep = (ms) => new Promise((done) => { setTimeout(done, ms); });

/** Lỗi do tệp không tồn tại hoặc bị chặn thì tải lại cũng vô ích. */
const worthRetry = (status) => status === 0 || status === 408 || status === 429 || status >= 500;

/** Chạy lại `job` khi hỏng. `job` ném lỗi có `final: true` thì dừng luôn. */
export async function withRetry(job, { tries = TRIES, wait = FIRST_WAIT, pause = sleep } = {}) {
  for (let i = 1; ; i++) {
    try {
      return await job(i);
    } catch (e) {
      if (e?.final || i >= tries) throw e;
      await pause(wait * 2 ** (i - 1));
    }
  }
}

/** Như fetch rồi đọc nội dung, nhưng tự tải lại khi đứt mạng, kể cả đứt giữa chừng lúc đang nhận dữ liệu. */
export function fetchBody(url, read = 'arrayBuffer', options = {}) {
  return withRetry(async () => {
    const res = await (options.fetch || fetch)(url);
    if (!res.ok) throw Object.assign(new Error(`${url}: ${res.status}`), { final: !worthRetry(res.status) });
    return res[read]();
  }, options);
}

/** Ảnh trên giao diện (thẻ, chân dung) tải hỏng thì tự tải lại tối đa 3 lần. Gọi một lần lúc mở trang. */
export function retryImages(root = document) {
  const failed = new WeakMap();
  root.addEventListener('error', ({ target: img }) => {
    const src = img?.tagName === 'IMG' ? img.getAttribute('src') : '';
    if (!src || src.startsWith('data:')) return;
    const before = failed.get(img);
    const count = before?.src === src ? before.count + 1 : 1;
    if (count >= TRIES) return;
    failed.set(img, { src, count });
    setTimeout(() => { if (img.getAttribute('src') === src) img.setAttribute('src', src); }, FIRST_WAIT * 2 ** (count - 1));
  }, true);
}
