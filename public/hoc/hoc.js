/** Trang tài liệu của từng tỉnh: ?tinh=<id>. Dữ liệu: data/province_lessons.json, data/landmarks_lore.json. */
const page = document.getElementById('page');
const pick = document.getElementById('pick');
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const getJson = async (name) => {
  const res = await fetch(`../data/${name}.json?v=1`);
  if (!res.ok) throw new Error(name);
  return res.json();
};
const SUBJECT = { history: 'Lịch sử', geography: 'Địa lí' };

function lessonCard(t) {
  return `<article class="lesson">
    <p class="where"><span><b>Lớp ${Number(t.grade)}</b> · ${SUBJECT[t.subject]} · Bài ${Number(t.lesson)}</span>
      <span class="${t.mention === 'direct' ? 'direct' : ''}">${t.mention === 'direct' ? 'Sách nhắc thẳng tới nơi này' : 'Nội dung liên quan'}</span></p>
    <h3>${esc(t.lessonTitle)}</h3>
    <p>${esc(t.summary)}</p>
    <p class="ask">${esc(t.question)}</p>
    <details><summary>Xem gợi ý</summary><p>${esc(t.hint)}</p></details>
  </article>`;
}

function render(name, l, lore, data) {
  page.innerHTML = `
    <h1>${esc(name)}</h1>
    <p class="intro">${esc(l.intro)}</p>
    <dl class="facts">${l.quickFacts.map((f) => `<div><dt>${esc(f.label)}</dt><dd>${esc(f.value)}</dd></div>`).join('')}</dl>
    <nav aria-label="Mục lục"><a href="#sgk">Trong sách giáo khoa</a><a href="#dia-li">Địa lí</a><a href="#lich-su">Lịch sử</a><a href="#cong-trinh">Công trình</a><a href="#tu-can-biet">Từ cần biết</a><a href="#nguon">Nguồn</a></nav>
    <p class="status">${esc(data.reviewStatus)}.</p>

    <h2 id="sgk">Trong sách giáo khoa</h2>
    <p class="book-note">Bộ sách ${esc(data.textbookSeries)}. ${esc(data.textbookNote)}</p>
    ${l.textbook.map(lessonCard).join('')}

    <h2 id="dia-li">Địa lí</h2>
    <div class="geo">${l.geography.map((g) => `<section><h3>${esc(g.title)}</h3><p>${esc(g.text)}</p></section>`).join('')}</div>

    <h2 id="lich-su">Lịch sử</h2>
    <ol class="time">${l.timeline.map((t) => `<li><span>${esc(t.time)}</span><div><h3>${esc(t.title)}</h3><p>${esc(t.text)}</p></div></li>`).join('')}</ol>
    <h2>Nhân vật gắn với ${esc(name)}</h2>
    <div class="people">${l.people.map((p) => `<section><h3>${esc(p.name)}</h3><p>${esc(p.text)}</p></section>`).join('')}</div>

    <h2 id="cong-trinh">Ba công trình trong trò chơi</h2>
    <div class="places">${lore.slice(0, 3).map((x) => `<article><img src="../assets/landmark_thumbs/${encodeURIComponent(x.id)}.webp" alt="Mô hình ${esc(x.name)}" width="320" height="240" /><h3>${esc(x.name)}</h3><p>${esc(x.summary)}</p><p>${esc(x.fact)}</p></article>`).join('')}</div>

    <h2 id="tu-can-biet">Từ cần biết</h2>
    <dl class="words">${l.words.map((w) => `<div><dt>${esc(w.word)}</dt><dd>${esc(w.meaning)}</dd></div>`).join('')}</dl>

    <h2 id="nguon">Nguồn</h2>
    <ul class="sources">${l.sources.map((s) => `<li><a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.title)}</a></li>`).join('')}</ul>`;
}

async function main() {
  const [data, lore, graph, brand] = await Promise.all(['province_lessons', 'landmarks_lore', 'board_graph', 'brand'].map(getJson));
  const nodes = Array.isArray(graph.nodes) ? graph.nodes : Object.values(graph.nodes);
  const names = new Map(nodes.filter((n) => n.type === 'province').map((n) => [n.id, n.name]));
  const ready = Object.keys(data.provinces).sort((a, b) => names.get(a).localeCompare(names.get(b), 'vi'));
  const id = new URLSearchParams(location.search).get('tinh');
  const lesson = Object.hasOwn(data.provinces, id || '') ? data.provinces[id] : null;

  pick.innerHTML = `${lesson ? '' : '<option value="">Chọn tỉnh</option>'}${ready.map((p) => `<option value="${esc(p)}" ${p === id ? 'selected' : ''}>${esc(names.get(p))}</option>`).join('')}`;
  pick.addEventListener('change', () => pick.value && (location.search = `?tinh=${pick.value}`));
  document.title = `${lesson ? names.get(id) : 'Tài liệu học'} | ${brand.name}`;

  if (lesson) render(names.get(id), lesson, lore.provinces?.[id] || [], data);
  else
    page.innerHTML = `<h1>Tài liệu học</h1><p class="intro">${names.has(id) ? `Tài liệu về ${esc(names.get(id))} đang được soạn. ` : ''}Các tỉnh đã có bài:</p><ul class="list">${ready.map((p) => `<li><a href="?tinh=${p}">${esc(names.get(p))}</a></li>`).join('')}</ul>`;
  if (location.hash) document.querySelector(location.hash)?.scrollIntoView();
}

document.getElementById('print').addEventListener('click', () => {
  document.querySelectorAll('details').forEach((d) => (d.open = false));
  window.print();
});
main().catch(() => {
  page.innerHTML = '<h1>Chưa tải được tài liệu</h1><p>Kiểm tra mạng rồi tải lại trang.</p>';
});
