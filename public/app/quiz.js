/*
 * quiz.js — Giao diện chế độ "Học mà chơi": lựa chọn ở sảnh (gồm cả độ dài ván thường), hộp câu hỏi, bảng kết quả và phần ôn lại cuối ván.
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
  const setUnlimited = (isUnlimited) => {
    box.classList.toggle('is-unlimited', isUnlimited);
    box.querySelectorAll('[data-game-length]').forEach((btn) => {
      btn.setAttribute('aria-pressed', String((btn.dataset.gameLength === 'unlimited') === isUnlimited));
    });
  };
  const save = () => {
    try {
      localStorage.setItem(SETTINGS_KEY, JSON.stringify({
        on: box.classList.contains('is-quiz'),
        grade: gradeSelect.value,
        rounds: roundsSelect.value,
        unlimited: box.classList.contains('is-unlimited')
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
  box.querySelectorAll('[data-game-length]').forEach((btn) => {
    btn.addEventListener('click', () => {
      setUnlimited(btn.dataset.gameLength === 'unlimited');
      save();
    });
  });
  gradeSelect.addEventListener('change', save);
  roundsSelect.addEventListener('change', save);
  setMode(Boolean(saved.on));
  setUnlimited(saved.unlimited === true);
}

/** Tuỳ chọn gửi kèm lệnh tạo phòng; ván thường chỉ gửi khi chọn không giới hạn vòng. */
export function getRoomOptions({ online = false } = {}) {
  const box = document.getElementById('quiz-lobby');
  if (!box?.classList.contains('is-quiz')) {
    return box?.classList.contains('is-unlimited') ? { unlimitedRounds: true } : {};
  }
  return {
    quizMode: true,
    quizGrade: Number(document.getElementById('quiz-grade').value) || 0,
    quizRounds: Number(document.getElementById('quiz-rounds').value) || 8,
    quizSeconds: online ? ONLINE_ANSWER_SECONDS : 0
  };
}

/** Dòng ghi chú ở phòng chờ để người vào sau biết loại ván; ván thường 24 vòng thì để trống. */
export function describeRoom(meta) {
  const quizMode = meta?.quizMode;
  if (!quizMode) return meta?.economy?.maxRounds === 0 ? '♾️ Chơi thường · không giới hạn vòng' : '';
  const grade = quizMode.quizGrade ? `câu hỏi đến lớp ${quizMode.quizGrade}` : 'câu hỏi lớp 6 đến 9';
  return `🧠 Học mà chơi · ${quizMode.quizRounds} vòng · ${grade}`;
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
  // Chơi chung một máy: playerId là người đang cầm máy, mọi dòng chữ ghi tên thay cho "Bạn".
  const isShared = () => Boolean(getState().sharedSeats);
  const isMe = (id) => !isShared() && id === getState().playerId;
  let current = { seq: 0, star: 0, answerIndex: null, submitting: false, shownAt: 0 };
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

  const submit = (star, answerIndex) => sendOnce('quiz:answer', {
    star,
    answerIndex,
    elapsedMs: current.shownAt ? Math.round(performance.now() - current.shownAt) : null
  });

  async function sendOnce(event, payload) {
    if (current.submitting) return;
    current.submitting = true;
    // Bot có thể trả lời xong ngay trong lệnh này nên lưu số thứ tự để không ghi nhầm sang câu sau.
    const seq = current.seq;
    shell.querySelectorAll('button').forEach((b) => { b.disabled = true; });
    const res = await send(event, payload);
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
    const lander = isMe(quiz.playerId) ? 'Bạn' : playerName(patch, quiz.playerId);
    if (quiz.tie) {
      const isLast = quiz.tie.round === quiz.tie.maxRounds;
      return {
        badge: `⚔️ Câu phân định ${quiz.tie.round}/${quiz.tie.maxRounds}`,
        title: nodeName(quiz.nodeId),
        lead: isLast
          ? 'Câu cuối cùng. Nhiều người cùng đúng thì ai trả lời nhanh hơn được đất.'
          : 'Các bạn đang hoà nhau. Ai là người duy nhất trả lời đúng thì được đất.'
      };
    }
    return {
      badge: '🏛️ Giành đất bằng kiến thức',
      title: nodeName(quiz.nodeId),
      lead: `${lander} vừa dừng ở đây. Ai đúng câu nhiều sao nhất thì được đất. Hoà nhau thì trả lời thêm câu khó hơn.`
    };
  }

  function starPickerHtml(quiz) {
    const values = starValues();
    const isPicking = quiz.stage === 'pick';
    return `
      <div class="quiz-section-title">Chọn độ khó (${isPicking ? 'đổi được đến khi bạn chốt' : 'chọn rồi không đổi được'})</div>
      <div class="quiz-star-row">
        ${quiz.questions.map((q) => `
          <button type="button" class="quiz-star-btn ${current.star === q.star ? 'is-picked' : ''}" data-quiz-star="${q.star}" ${isPicking ? `aria-pressed="${current.star === q.star}"` : ''}>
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

  /** Dòng lựa chọn của từng người; đang chọn mức sao thì ai cũng thấy người khác chọn mức nào. */
  function participantsHtml(quiz, patch) {
    const myId = getState().playerId;
    const isPicking = quiz.stage === 'pick';
    const list = quiz.participants.filter((pt) => pt.id !== myId);
    if (!list.length) return '';
    return `
      ${isPicking ? '<div class="quiz-section-title">Các bạn khác đang chọn</div>' : ''}
      <div class="quiz-others" aria-live="polite">${list.map((pt) => {
        const picked = pt.star ? `<span class="quiz-stars">${'★'.repeat(pt.star)}</span>` : '';
        let status = '';
        if (isPicking) status = pt.done ? (pt.star ? 'đã chốt' : 'bỏ qua') : pt.star ? 'đang cân nhắc' : 'chưa chọn';
        else if (pt.star === 0) status = 'bỏ qua';
        return `<span class="quiz-chip ${isPicking && pt.done ? 'is-locked' : ''}">${pt.done ? '✅' : '💭'} ${escapeHtml(playerName(patch, pt.id))} ${picked} ${status}</span>`;
      }).join('')}</div>`;
  }

  function actionsHtml(quiz, question) {
    const isPicking = quiz.stage === 'pick';
    const main = isPicking
      ? `<button type="button" id="quiz-lock" class="btn btn-emerald" ${current.star ? '' : 'disabled'}>${current.star ? `Chốt câu ${current.star} sao` : 'Hãy chọn mức sao'}</button>`
      : question ? `<button type="button" id="quiz-submit" class="btn btn-emerald" ${current.answerIndex === null ? 'disabled' : ''}>Chốt đáp án</button>` : '';
    return `
      <div class="quiz-actions">
        <button type="button" id="quiz-skip" class="btn btn-ghost">${quiz.kind === 'payment' ? 'Không trả lời, nộp đủ' : 'Bỏ qua'}</button>
        ${main}
      </div>`;
  }

  const seatChipHtml = (patch, text) => {
    const id = getState().playerId;
    return `<p class="quiz-seat"><i style="background:${getPlayerColor(id)}"></i><b>${escapeHtml(playerName(patch, id))}</b> ${text}</p>`;
  };

  /** Chung một máy, nhiều người cùng trả lời: mời từng người cầm máy, bấm rồi câu hỏi mới hiện và mới tính giờ. */
  function needsHandover(quiz) {
    const seats = getState().sharedSeats;
    return Boolean(seats) && quiz.stage === 'answer' && !current.handedOver
      && quiz.participants.filter((pt) => pt.star !== 0 && seats.includes(pt.id)).length > 1;
  }

  function renderHandover(quiz, patch) {
    const head = headerHtml(quiz, patch);
    shell.classList.remove('is-picking');
    shell.innerHTML = `
      <div class="quiz-head"><span class="quiz-badge">${head.badge}</span></div>
      <h2 class="quiz-title" id="quiz-title">Mời ${escapeHtml(playerName(patch, getState().playerId))} cầm máy</h2>
      <p class="quiz-lead">Các bạn khác quay đi, để ${escapeHtml(playerName(patch, getState().playerId))} tự đọc câu hỏi và chọn đáp án.</p>
      <div class="quiz-actions"><button type="button" id="quiz-handover" class="btn btn-emerald">Mở câu hỏi</button></div>`;
    document.getElementById('quiz-handover').onclick = () => {
      if (performance.now() - getState().seatSince < 500) return; // cú chạm dư của người vừa chốt
      current.handedOver = true;
      current.shownAt = performance.now();
      renderedKey = '';
      render(getState().patch);
    };
    shell.scrollTop = 0;
    modal.classList.remove('hidden');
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
    const isPicking = quiz.stage === 'pick';
    if (current.seq !== quiz.seq || current.playerId !== state.playerId) {
      const onlyStar = !isPicking && quiz.questions.length === 1 ? quiz.questions[0].star : 0;
      current = { seq: quiz.seq, playerId: state.playerId, star: mine.star || onlyStar, answerIndex: null, submitting: false, shownAt: performance.now() };
    }
    const doneKey = quiz.participants.map((pt) => `${Number(pt.done)}${pt.star ?? ''}`).join('.');
    const key = [quiz.seq, state.playerId, current.star, current.answerIndex, doneKey].join(':');
    if (key === renderedKey) return;
    const isNewQuiz = !renderedKey.startsWith(`${quiz.seq}:${state.playerId}:`);
    renderedKey = key;
    if (!mine.done && needsHandover(quiz)) {
      renderHandover(quiz, patch);
      return;
    }

    const head = headerHtml(quiz, patch);
    const question = isPicking ? null : quiz.questions.find((q) => q.star === current.star);
    const waiting = mine.done;
    const waitingText = isShared()
      ? '✅ Đã chốt xong, đang chờ bot...'
      : isPicking
      ? `✅ ${mine.star ? `Bạn đã chốt câu ${mine.star} sao` : 'Bạn đã bỏ qua'}. Câu hỏi mở ra khi mọi người chốt xong.`
      : `✅ ${mine.star === 0 ? 'Bạn đã bỏ qua' : 'Đã chốt'}. Đang chờ các bạn khác trả lời...`;
    const scrollTop = shell.scrollTop;
    const showFacts = quiz.kind === 'land' && quiz.facts.length > 0;
    shell.classList.toggle('is-picking', isPicking);
    shell.innerHTML = `
      <div class="quiz-head">
        <span class="quiz-badge">${head.badge}</span>
        ${typeof quiz.secondsLeft === 'number' ? '<span id="quiz-countdown" class="quiz-countdown"></span>' : ''}
      </div>
      <h2 class="quiz-title" id="quiz-title">${escapeHtml(head.title)}</h2>
      <p class="quiz-lead">${escapeHtml(head.lead)}</p>
      ${isShared() && !waiting ? seatChipHtml(patch, isPicking ? 'chọn mức sao' : 'trả lời') : ''}
      ${isPicking ? participantsHtml(quiz, patch) : ''}
      ${showFacts ? `<div class="quiz-facts"><div class="quiz-section-title">📖 Thẻ tư liệu</div><ul>${quiz.facts.map((f) => `<li>${escapeHtml(f)}</li>`).join('')}</ul></div>` : ''}
      ${waiting ? `<p class="quiz-waiting">${waitingText}</p>` : question ? questionHtml(question) : starPickerHtml(quiz)}
      ${isPicking ? '' : participantsHtml(quiz, patch)}
      ${waiting ? '' : actionsHtml(quiz, question)}`;
    // Người khác đổi lựa chọn thì hộp vẽ lại, giữ nguyên chỗ đang đọc.
    shell.scrollTop = scrollTop;

    shell.querySelectorAll('[data-quiz-star]').forEach((btn) => {
      btn.onclick = () => {
        current.star = Number(btn.dataset.quizStar);
        // Gửi ngay để cả bàn thấy mình đang nghiêng về mức nào.
        if (isPicking) send('quiz:pick', { star: current.star, lock: false }, { quiet: true });
        render(getState().patch);
        shell.querySelector(`[data-quiz-star="${current.star}"]`)?.focus({ preventScroll: true });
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
    document.getElementById('quiz-skip')?.addEventListener('click', () => (isPicking ? sendOnce('quiz:pick', { star: 0, lock: true }) : submit(0, null)));
    document.getElementById('quiz-lock')?.addEventListener('click', () => sendOnce('quiz:pick', { star: current.star, lock: true }));
    document.getElementById('quiz-submit')?.addEventListener('click', () => submit(current.star, current.answerIndex));
    modal.classList.remove('hidden');
    if (isNewQuiz) {
      shell.scrollTop = 0;
      startCountdown(quiz, patch);
    }
    tickCountdown();
  }

  function revealHtml(reveal, entries, patch, isOpen) {
    const mine = entries.find((e) => isMe(e.playerId) && e.star === reveal.star);
    const pickedBy = (i) => entries.filter((e) => e.star === reveal.star && e.answerIndex === i);
    return `
      <details class="quiz-reveal" ${isOpen ? 'open' : ''}>
        <summary><span class="quiz-stars">${starText(reveal.star)}</span> ${isShared() ? `Câu ${reveal.star} sao` : mine ? 'Câu của bạn' : 'Câu của bạn khác'}</summary>
        <p class="quiz-question">${escapeHtml(reveal.question)}</p>
        ${linesHtml(reveal.lines)}
        <div class="quiz-options">
          ${reveal.options.map((opt, i) => {
            const isRight = i === reveal.answerIndex;
            const isMyWrong = !isRight && (isShared() ? pickedBy(i).length > 0 : mine?.answerIndex === i);
            const names = pickedBy(i).map((e) => (isMe(e.playerId) ? 'Bạn' : playerName(patch, e.playerId)));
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
    const { sharedSeats, playerId } = getState();
    return ev.data.entries.some((e) => (sharedSeats || [playerId]).includes(e.playerId));
  }

  /** Chung một máy: cả bàn cùng xem một bảng nên tiêu đề ghi tên người. */
  function sharedTitle({ entries, winnerId, discount, nextTie, kind, nodeId }, patch) {
    if (nextTie) return '⚔️ Hoà nhau, vào câu phân định!';
    if (winnerId) return `🎉 ${playerName(patch, winnerId)} giành được ${nodeName(nodeId)}!`;
    if (kind === 'land') return `Chưa ai giành được ${nodeName(nodeId)}`;
    const [entry] = entries;
    const name = playerName(patch, entry.playerId);
    if (!entry.star) return `${name} bỏ qua câu này`;
    if (!entry.correct) return `${name} trả lời chưa đúng`;
    return `👏 ${name} trả lời đúng!${discount ? ` Giảm ${fmtMoney(discount)}` : ''}`;
  }

  function showResult(ev, patch, { autoCloseMs = 0 } = {}) {
    const { entries, reveals, winnerId, bonuses = [], discount, nextTie } = ev.data;
    const state = getState();
    const mine = entries.find((e) => e.playerId === state.playerId);
    const myBonus = bonuses.find((b) => b.playerId === state.playerId);
    let title = 'Bạn đã bỏ qua câu này';
    if (nextTie) title = nextTie.playerIds.includes(state.playerId) ? '⚔️ Hoà nhau! Bạn vào câu phân định' : 'Hoà nhau, cần thêm câu phân định';
    else if (winnerId === state.playerId) title = `🎉 Bạn giành được ${nodeName(ev.data.nodeId)}!`;
    else if (mine?.correct && myBonus) title = `👏 Đúng rồi! Thưởng ${fmtMoney(myBonus.amount)}`;
    else if (mine?.correct && discount) title = `👏 Đúng rồi! Giảm ${fmtMoney(discount)}`;
    else if (mine?.correct) title = '👏 Đúng rồi!';
    else if (mine?.star) title = 'Chưa đúng, xem lại nhé';
    if (isShared()) title = sharedTitle(ev.data, patch);
    const winnerStar = entries.find((e) => e.playerId === winnerId)?.star;
    const openStar = (isShared() ? winnerStar : mine?.star) || reveals[0]?.star;
    const sorted = reveals.slice().sort((a, b) => Number(b.star === openStar) - Number(a.star === openStar));

    clearInterval(countdownTimer);
    renderedKey = '';
    shell.classList.remove('is-picking');
    shell.innerHTML = `
      <div class="quiz-head"><span class="quiz-badge">📣 Đáp án</span></div>
      <h2 class="quiz-title" id="quiz-title">${escapeHtml(title)}</h2>
      ${ev.data.kind === 'land' ? `<p class="quiz-lead">${escapeHtml(ev.text)}</p>
      <div class="quiz-others">${entries.map((e) => `
        <span class="quiz-chip ${e.playerId === winnerId ? 'is-winner' : ''}">
          <i style="background:${getPlayerColor(e.playerId)}"></i>${escapeHtml(isMe(e.playerId) ? 'Bạn' : playerName(patch, e.playerId))}
          ${e.star ? `<span class="quiz-stars">${'★'.repeat(e.star)}</span> ${e.correct ? 'đúng' : 'sai'}` : 'bỏ qua'}
        </span>`).join('')}</div>` : ''}
      ${sorted.map((r) => revealHtml(r, entries, patch, r.star === openStar)).join('')}
      <div class="quiz-actions"><button type="button" id="quiz-continue" class="btn btn-emerald">${nextTie && (isShared() || nextTie.playerIds.includes(state.playerId)) ? `Vào câu ${nextTie.star} sao` : 'Tiếp tục'}</button></div>`;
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
    const { sharedSeats, playerId } = getState();
    const reviews = (sharedSeats || [playerId]).map((id) => ({ id, list: patch.quizReview[id] || [] })).filter((r) => r.list.length);
    box.innerHTML = `
      <div class="quiz-section-title">🧠 Trả lời đúng</div>
      <div class="quiz-others">${patch.players.map((p) => `<span class="quiz-chip"><i style="background:${getPlayerColor(p.id)}"></i>${escapeHtml(p.name)}: ${p.quiz.correct}/${p.quiz.answered} câu</span>`).join('')}</div>
      ${reviews.map(({ id, list }) => {
        const title = `📚 ${list.length} câu ${escapeHtml(isMe(id) ? 'bạn' : playerName(patch, id))} nên xem lại`;
        const items = `<ol class="quiz-review-list">${list.map((q) => `
          <li><strong>${escapeHtml(q.question)}</strong>${linesHtml(q.lines)}
            <div>✓ ${escapeHtml(q.answer)}</div><div class="quiz-explain">💡 ${escapeHtml(q.explanation)}</div></li>`).join('')}</ol>`;
        return isShared()
          ? `<details class="quiz-reveal"><summary>${title}</summary>${items}</details>`
          : `<div class="quiz-section-title">${title}</div>${items}`;
      }).join('')}`;
    box.classList.remove('hidden');
  }

  return { render, showResult, shouldShowResult, renderReview };
}
