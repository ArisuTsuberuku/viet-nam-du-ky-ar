/*
 * quiz.js — Giao diện chế độ "Học mà chơi": lựa chọn ở sảnh, hộp câu hỏi, bảng kết quả và phần ôn lại cuối ván.
 * main.js chỉ gọi vào đây; mọi luật tính điểm nằm ở src/engine/QuizMode.mjs.
 */

const SETTINGS_KEY = 'vn34_ar_quiz_settings';
const ONLINE_ANSWER_SECONDS = 90;
const OPTION_LETTERS = ['A', 'B', 'C', 'D'];
const DEFAULT_STAR_VALUES = { 1: 10, 2: 50, 3: 100 };
const TYPE_LABELS = {
  choice: 'Chọn đáp án',
  true_false: 'Đúng hay sai',
  riddle: 'Đoán qua gợi ý',
  order: 'Xếp thứ tự',
  match: 'Nối cặp',
  number: 'Câu số'
};
const SUBJECT_LABELS = { history: 'Lịch sử', geography: 'Địa lí' };
/* Nhãn cho câu rèn kĩ năng hoặc tích hợp, để người học không nhầm sang nội dung của bài. */
const SKILL_LABELS = { reading_sources: 'Kĩ năng đọc tư liệu', integrated_civics: 'Tích hợp Giáo dục công dân', local_knowledge: 'Hiểu biết địa phương' };

const starText = (star) => '★'.repeat(star) + '☆'.repeat(3 - star);

function escapeHtml(text) {
  return String(text ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function linesHtml(lines) {
  return lines?.length ? `<ul class="quiz-lines">${lines.map((l) => `<li>${escapeHtml(l)}</li>`).join('')}</ul>` : '';
}

// ---------------------------------------------------------------------------
// Lựa chọn ở sảnh
// ---------------------------------------------------------------------------

export function initQuizLobby() {
  const box = document.getElementById('quiz-lobby');
  if (!box) return;
  let saved = {};
  try {
    saved = JSON.parse(localStorage.getItem(SETTINGS_KEY) || '{}');
  } catch {
    // Trình duyệt chặn bộ nhớ: dùng lựa chọn mặc định.
  }
  const gradeSelect = document.getElementById('quiz-grade');
  const roundsSelect = document.getElementById('quiz-rounds');
  if (saved.grade) gradeSelect.value = saved.grade;
  if (saved.rounds) roundsSelect.value = saved.rounds;
  const setMode = (isQuiz) => {
    box.classList.toggle('is-quiz', isQuiz);
    box.querySelectorAll('[data-play-mode]').forEach((btn) => {
      btn.setAttribute('aria-pressed', String((btn.dataset.playMode === 'quiz') === isQuiz));
    });
  };
  const save = () => {
    try {
      localStorage.setItem(SETTINGS_KEY, JSON.stringify({
        on: box.classList.contains('is-quiz'),
        grade: gradeSelect.value,
        rounds: roundsSelect.value
      }));
    } catch {
      // Không lưu được thì lần sau chọn lại.
    }
  };
  box.querySelectorAll('[data-play-mode]').forEach((btn) => {
    btn.addEventListener('click', () => {
      setMode(btn.dataset.playMode === 'quiz');
      save();
    });
  });
  gradeSelect.addEventListener('change', save);
  roundsSelect.addEventListener('change', save);
  setMode(Boolean(saved.on));
}

/** Tuỳ chọn gửi kèm lệnh tạo phòng; ván thường trả về đối tượng rỗng. */
export function getRoomOptions({ online = false } = {}) {
  const box = document.getElementById('quiz-lobby');
  if (!box?.classList.contains('is-quiz')) return {};
  return {
    quizMode: true,
    quizGrade: Number(document.getElementById('quiz-grade').value) || 0,
    quizRounds: Number(document.getElementById('quiz-rounds').value) || 8,
    quizSeconds: online ? ONLINE_ANSWER_SECONDS : 0
  };
}

export function describeQuizSettings(quizMode) {
  if (!quizMode) return '';
  const grade = quizMode.quizGrade ? `câu hỏi đến lớp ${quizMode.quizGrade}` : 'câu hỏi lớp 6 đến 9';
  return `Học mà chơi · ${quizMode.quizRounds} vòng · ${grade}`;
}

// ---------------------------------------------------------------------------
// Hộp câu hỏi và bảng kết quả
// ---------------------------------------------------------------------------

/**
 * @param {object} deps getState() trả về state của main.js; send(event, payload) gửi lệnh lên bộ máy.
 */
export function createQuizUi({ getState, send, fmtMoney, getPlayerColor }) {
  const modal = document.getElementById('quiz-modal');
  const shell = document.getElementById('quiz-shell');
  let current = { seq: 0, star: 0, answerIndex: null, submitting: false };
  let countdownTimer = null;
  let tickCountdown = () => {};
  let renderedKey = '';

  const starValues = () => getState().boardGraph?.meta?.quizMode?.starValues || DEFAULT_STAR_VALUES;
  const nodeName = (id) => getState().nodeById.get(id)?.name || '';
  const playerName = (patch, id) => patch?.players?.find((p) => p.id === id)?.name || 'Người chơi';

  function hide() {
    clearInterval(countdownTimer);
    renderedKey = '';
    modal.classList.add('hidden');
  }

  async function submit(star, answerIndex) {
    if (current.submitting) return;
    current.submitting = true;
    // Bot có thể trả lời xong ngay trong lệnh này nên lưu số thứ tự để không ghi nhầm sang câu sau.
    const seq = current.seq;
    shell.querySelectorAll('button').forEach((b) => { b.disabled = true; });
    const res = await send('quiz:answer', { star, answerIndex });
    if (current.seq === seq && res?.ok === false) {
      current.submitting = false;
      renderedKey = '';
      render(getState().patch);
    }
  }

  function startCountdown(quiz, patch) {
    clearInterval(countdownTimer);
    tickCountdown = () => {};
    if (typeof quiz.secondsLeft !== 'number') return;
    const receivedAt = patch._receivedAt || performance.now();
    let lastExpireAt = 0;
    tickCountdown = () => {
      const left = quiz.secondsLeft - (performance.now() - receivedAt) / 1000;
      const el = document.getElementById('quiz-countdown');
      if (el) {
        el.textContent = `⏱ ${Math.max(0, Math.ceil(left))} giây`;
        el.classList.toggle('is-urgent', left <= 15);
      }
      // Máy chủ chừa thêm vài giây cho đường truyền; báo lại đều đặn đến khi lượt hỏi được chốt.
      if (left < -2 && performance.now() - lastExpireAt > 4000) {
        lastExpireAt = performance.now();
        send('quiz:expire', {}, { quiet: true });
      }
    };
    countdownTimer = setInterval(tickCountdown, 500);
  }

  function headerHtml(quiz, patch) {
    const values = starValues();
    if (quiz.kind === 'payment') {
      return {
        badge: '💸 Trả lời để giảm tiền',
        title: `Phải nộp ${fmtMoney(quiz.amount)} ở ${nodeName(quiz.nodeId)}`,
        lead: 'Đúng thì được trừ theo số sao. Sai thì nộp đủ, không phạt thêm.'
      };
    }
    if (quiz.kind === 'card') {
      const value = values[quiz.questions[0]?.star];
      return {
        badge: quiz.card?.deck === 'chest' ? '🏮 Câu hỏi của Thẻ Lễ Hội' : '🎒 Câu hỏi của Thẻ Hành Trình',
        title: quiz.card?.title || 'Thẻ sự kiện',
        lead: `${quiz.card?.desc || ''} ${quiz.card?.direction === 'pay'
          ? `Trả lời đúng được giảm đến ${fmtMoney(value)}.`
          : 'Trả lời đúng nhận đủ, chưa đúng nhận một nửa.'}`
      };
    }
    const lander = quiz.playerId === getState().playerId ? 'Bạn' : playerName(patch, quiz.playerId);
    return {
      badge: '🏛️ Giành đất bằng kiến thức',
      title: nodeName(quiz.nodeId),
      lead: `${lander} vừa dừng ở đây. Ai đúng câu nhiều sao nhất thì được đất, bằng sao thì ${lander === 'Bạn' ? 'bạn' : lander} được ưu tiên.`
    };
  }

  function starPickerHtml(quiz) {
    const values = starValues();
    return `
      <div class="quiz-section-title">Chọn độ khó (chọn rồi không đổi được)</div>
      <div class="quiz-star-row">
        ${quiz.questions.map((q) => `
          <button type="button" class="quiz-star-btn" data-quiz-star="${q.star}">
            <span class="quiz-stars">${starText(q.star)}</span>
            <strong>${['', 'Dễ', 'Vừa', 'Khó'][q.star]}</strong>
            <span class="quiz-star-note">${escapeHtml(SUBJECT_LABELS[q.subject] || 'Sử – Địa')} · Lớp ${q.grade}</span>
            ${quiz.kind === 'payment' ? `<span class="quiz-star-note">Giảm ${fmtMoney(Math.min(quiz.amount, values[q.star]))}</span>` : `<span class="quiz-star-note">${TYPE_LABELS[q.type] || ''}</span>`}
          </button>`).join('')}
      </div>`;
  }

  function questionHtml(question) {
    return `
      <div class="quiz-section-title"><span class="quiz-stars">${starText(question.star)}</span> ${TYPE_LABELS[question.type] || 'Câu hỏi'} · Lớp ${question.grade}${SKILL_LABELS[question.skill] ? ` · ${SKILL_LABELS[question.skill]}` : ''}</div>
      <p class="quiz-question">${escapeHtml(question.question)}</p>
      ${linesHtml(question.lines)}
      <div class="quiz-options" role="group" aria-label="Các phương án">
        ${question.options.map((opt, i) => `
          <button type="button" class="quiz-option ${current.answerIndex === i ? 'is-picked' : ''}" data-quiz-option="${i}" aria-pressed="${current.answerIndex === i}">
            <span class="quiz-letter">${OPTION_LETTERS[i]}</span><span>${escapeHtml(opt)}</span>
          </button>`).join('')}
      </div>`;
  }

  /** Vẽ hộp câu hỏi theo trạng thái ván; gọi lại nhiều lần vẫn giữ lựa chọn đang làm dở. */
  function render(patch) {
    const state = getState();
    const quiz = patch?.quiz;
    const mine = quiz?.participants.find((pt) => pt.id === state.playerId);
    if (!quiz || !mine || state.animStage !== 'idle' || patch.phase === 'GAME_OVER') {
      hide();
      return;
    }
    if (current.seq !== quiz.seq) {
      current = { seq: quiz.seq, star: quiz.questions.length === 1 ? quiz.questions[0].star : 0, answerIndex: null, submitting: false };
    }
    const doneKey = quiz.participants.map((pt) => Number(pt.done)).join('');
    const key = [quiz.seq, current.star, current.answerIndex, doneKey].join(':');
    if (key === renderedKey) return;
    const isNewQuiz = !renderedKey.startsWith(`${quiz.seq}:`);
    renderedKey = key;

    const head = headerHtml(quiz, patch);
    const question = quiz.questions.find((q) => q.star === current.star);
    const others = quiz.participants.filter((pt) => pt.id !== state.playerId);
    const waiting = mine.done;
    const showFacts = quiz.kind === 'land' && quiz.facts.length > 0;
    shell.innerHTML = `
      <div class="quiz-head">
        <span class="quiz-badge">${head.badge}</span>
        ${typeof quiz.secondsLeft === 'number' ? '<span id="quiz-countdown" class="quiz-countdown"></span>' : ''}
      </div>
      <h2 class="quiz-title" id="quiz-title">${escapeHtml(head.title)}</h2>
      <p class="quiz-lead">${escapeHtml(head.lead)}</p>
      ${showFacts ? `<div class="quiz-facts"><div class="quiz-section-title">📖 Thẻ tư liệu</div><ul>${quiz.facts.map((f) => `<li>${escapeHtml(f)}</li>`).join('')}</ul></div>` : ''}
      ${waiting ? '<p class="quiz-waiting">✅ Đã chốt. Đang chờ các bạn khác trả lời...</p>' : question ? questionHtml(question) : starPickerHtml(quiz)}
      ${others.length ? `<div class="quiz-others">${others.map((pt) => `<span class="quiz-chip">${pt.done ? '✅' : '💭'} ${escapeHtml(playerName(patch, pt.id))}</span>`).join('')}</div>` : ''}
      ${waiting ? '' : `
      <div class="quiz-actions">
        <button type="button" id="quiz-skip" class="btn btn-ghost">${quiz.kind === 'payment' ? 'Không trả lời, nộp đủ' : 'Bỏ qua'}</button>
        ${question ? `<button type="button" id="quiz-submit" class="btn btn-emerald" ${current.answerIndex === null ? 'disabled' : ''}>Chốt đáp án</button>` : ''}
      </div>`}`;

    shell.querySelectorAll('[data-quiz-star]').forEach((btn) => {
      btn.onclick = () => {
        current.star = Number(btn.dataset.quizStar);
        render(getState().patch);
      };
    });
    shell.querySelectorAll('[data-quiz-option]').forEach((btn) => {
      btn.onclick = () => {
        current.answerIndex = Number(btn.dataset.quizOption);
        const scroll = shell.scrollTop;
        render(getState().patch);
        shell.scrollTop = scroll;
        shell.querySelector(`[data-quiz-option="${current.answerIndex}"]`)?.focus({ preventScroll: true });
      };
    });
    document.getElementById('quiz-skip')?.addEventListener('click', () => submit(0, null));
    document.getElementById('quiz-submit')?.addEventListener('click', () => submit(current.star, current.answerIndex));
    modal.classList.remove('hidden');
    if (isNewQuiz) {
      shell.scrollTop = 0;
      startCountdown(quiz, patch);
    }
    tickCountdown();
  }

  function revealHtml(reveal, entries, patch, isOpen) {
    const mine = entries.find((e) => e.playerId === getState().playerId && e.star === reveal.star);
    const pickedBy = (i) => entries.filter((e) => e.star === reveal.star && e.answerIndex === i);
    return `
      <details class="quiz-reveal" ${isOpen ? 'open' : ''}>
        <summary><span class="quiz-stars">${starText(reveal.star)}</span> ${mine ? 'Câu của bạn' : 'Câu của bạn khác'}</summary>
        <p class="quiz-question">${escapeHtml(reveal.question)}</p>
        ${linesHtml(reveal.lines)}
        <div class="quiz-options">
          ${reveal.options.map((opt, i) => {
            const isRight = i === reveal.answerIndex;
            const isMyWrong = mine?.answerIndex === i && !isRight;
            const names = pickedBy(i).map((e) => (e.playerId === getState().playerId ? 'Bạn' : playerName(patch, e.playerId)));
            return `<div class="quiz-option is-static ${isRight ? 'is-correct' : isMyWrong ? 'is-wrong' : ''}">
              <span class="quiz-letter">${isRight ? '✓' : isMyWrong ? '✗' : OPTION_LETTERS[i]}</span>
              <span>${escapeHtml(opt)}${names.length ? `<em class="quiz-picked-by">${escapeHtml(names.join(', '))} chọn</em>` : ''}</span>
            </div>`;
          }).join('')}
        </div>
        <p class="quiz-explain">💡 ${escapeHtml(reveal.explanation)}</p>
      </details>`;
  }

  /** Người ngồi máy này có cần xem bảng đáp án không (người khác trả lời riêng thì chỉ hiện dòng tin). */
  function shouldShowResult(ev) {
    return ev.data.entries.some((e) => e.playerId === getState().playerId);
  }

  function showResult(ev, patch, { autoCloseMs = 0 } = {}) {
    const { entries, reveals, winnerId, bonuses = [], discount } = ev.data;
    const state = getState();
    const mine = entries.find((e) => e.playerId === state.playerId);
    const myBonus = bonuses.find((b) => b.playerId === state.playerId);
    let title = 'Bạn đã bỏ qua câu này';
    if (winnerId === state.playerId) title = `🎉 Bạn giành được ${nodeName(ev.data.nodeId)}!`;
    else if (mine?.correct && myBonus) title = `👏 Đúng rồi! Thưởng ${fmtMoney(myBonus.amount)}`;
    else if (mine?.correct && discount) title = `👏 Đúng rồi! Giảm ${fmtMoney(discount)}`;
    else if (mine?.correct) title = '👏 Đúng rồi!';
    else if (mine?.star) title = 'Chưa đúng, xem lại nhé';
    const openStar = mine?.star || reveals[0]?.star;
    const sorted = reveals.slice().sort((a, b) => Number(b.star === openStar) - Number(a.star === openStar));

    clearInterval(countdownTimer);
    renderedKey = '';
    shell.innerHTML = `
      <div class="quiz-head"><span class="quiz-badge">📣 Đáp án</span></div>
      <h2 class="quiz-title" id="quiz-title">${escapeHtml(title)}</h2>
      ${ev.data.kind === 'land' ? `<p class="quiz-lead">${escapeHtml(ev.text)}</p>
      <div class="quiz-others">${entries.map((e) => `
        <span class="quiz-chip ${e.playerId === winnerId ? 'is-winner' : ''}">
          <i style="background:${getPlayerColor(e.playerId)}"></i>${escapeHtml(e.playerId === state.playerId ? 'Bạn' : playerName(patch, e.playerId))}
          ${e.star ? `<span class="quiz-stars">${'★'.repeat(e.star)}</span> ${e.correct ? 'đúng' : 'sai'}` : 'bỏ qua'}
        </span>`).join('')}</div>` : ''}
      ${sorted.map((r) => revealHtml(r, entries, patch, r.star === openStar)).join('')}
      <div class="quiz-actions"><button type="button" id="quiz-continue" class="btn btn-emerald">Tiếp tục</button></div>`;
    shell.scrollTop = 0;
    modal.classList.remove('hidden');

    return new Promise((resolve) => {
      let timer = null;
      const finish = () => {
        clearTimeout(timer);
        if (state._activeCardResolve === finish) state._activeCardResolve = null;
        hide();
        resolve();
      };
      // Dùng chung chốt với hộp thẻ sự kiện để nút "Tua nhanh" cũng đóng được bảng này.
      state._activeCardResolve = finish;
      const btn = document.getElementById('quiz-continue');
      btn.onclick = finish;
      btn.focus({ preventScroll: true });
      if (autoCloseMs) timer = setTimeout(finish, autoCloseMs);
    });
  }

  /** Cuối ván: số câu đúng của từng người và các câu mình sai để ôn lại. */
  function renderReview(patch) {
    const box = document.getElementById('quiz-review');
    if (!box) return;
    if (!patch?.quizReview) {
      box.classList.add('hidden');
      return;
    }
    const mine = patch.quizReview[getState().playerId] || [];
    box.innerHTML = `
      <div class="quiz-section-title">🧠 Trả lời đúng</div>
      <div class="quiz-others">${patch.players.map((p) => `<span class="quiz-chip"><i style="background:${getPlayerColor(p.id)}"></i>${escapeHtml(p.name)}: ${p.quiz.correct}/${p.quiz.answered} câu</span>`).join('')}</div>
      ${mine.length ? `
        <div class="quiz-section-title">📚 ${mine.length} câu bạn nên xem lại</div>
        <ol class="quiz-review-list">${mine.map((q) => `
          <li><strong>${escapeHtml(q.question)}</strong>${linesHtml(q.lines)}
            <div>✓ ${escapeHtml(q.answer)}</div><div class="quiz-explain">💡 ${escapeHtml(q.explanation)}</div></li>`).join('')}</ol>` : ''}`;
    box.classList.remove('hidden');
  }

  return { render, showResult, shouldShowResult, renderReview };
}
