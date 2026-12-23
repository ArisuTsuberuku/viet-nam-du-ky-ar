/**
 * Phần "Bài học của tỉnh" trong tab Học và liên kết sang trang tài liệu riêng (public/hoc/).
 * Nội dung nằm ở data/province_lessons.json; tỉnh chưa có bài thì mọi hàm trả về null để giao diện cũ hiển thị.
 */
let lessonsPromise = null;
let lessonsData = null;

const esc = (s) =>
  String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

/** Chỉ tải khi mở tab Học lần đầu, để không làm chậm lúc vào game. */
export function loadProvinceLessons() {
  if (!lessonsPromise) {
    lessonsPromise = fetch('./data/province_lessons.json?v=2')
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => (lessonsData = d))
      .catch(() => {
        lessonsPromise = null;
        return null;
      });
  }
  return lessonsPromise;
}

export function getProvinceLesson(provinceId) {
  return lessonsData?.provinces?.[provinceId] || null;
}

export const lessonsLoaded = () => Boolean(lessonsData);

export function provinceLessonHtml(provinceId, landmarksHtml = '') {
  const l = getProvinceLesson(provinceId);
  if (!l) return null;
  const direct = l.textbook.filter((t) => t.mention === 'direct').length;
  return `
    <p class="lesson-status">${esc(lessonsData.reviewStatus)}.</p>
    <p class="lesson-intro">${esc(l.intro)}</p>
    <a class="lesson-open" href="./hoc/index.html?tinh=${encodeURIComponent(provinceId)}" target="_blank" rel="noopener">
      <strong>Mở trang tài liệu</strong>
      <span>${l.textbook.length} bài trong sách giáo khoa${direct ? `, ${direct} bài nhắc thẳng tới nơi này` : ''}. Có câu hỏi gợi mở.</span>
    </a>
    <dl class="lesson-facts">${l.quickFacts.map((f) => `<div><dt>${esc(f.label)}</dt><dd>${esc(f.value)}</dd></div>`).join('')}</dl>
    <h4 class="lesson-h">Địa lí</h4>
    ${l.geography.map((g) => `<div class="learn-box"><strong>${esc(g.title)}</strong><br/>${esc(g.text)}</div>`).join('')}
    <h4 class="lesson-h">Lịch sử</h4>
    <ol class="lesson-timeline">${l.timeline
      .map((t) => `<li><span>${esc(t.time)}</span><strong>${esc(t.title)}</strong><p>${esc(t.text)}</p></li>`)
      .join('')}</ol>
    <h4 class="lesson-h">Ba công trình trên ô đất</h4>
    ${landmarksHtml}`;
}
