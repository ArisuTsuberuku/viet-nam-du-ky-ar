/**
 * handBag.js — Túi thẻ: xem lại chức năng các thẻ đang giữ bất cứ lúc nào, và dùng thẻ khi luật cho phép.
 * Luật "lúc nào dùng được" lấy từ engine/HeldCards.mjs, máy chủ cũng dùng đúng tệp đó.
 */
import { HELD_CARD_WHEN, heldCardBlockReason, upgradeCostOf } from '../engine/HeldCards.mjs';

const CARD_UI = {
  get_out_of_jail_free: { icon: '🎫', short: 'Vé Qua Phà', use: 'Rời bến ngay' },
  choose_destination: { icon: '🧭', short: 'Hộ Chiếu', use: 'Chọn nơi đến', pick: true },
  remote_upgrade_stage2: { icon: '🏗️', short: 'Giấy Phép Bậc 2', use: 'Chọn tỉnh', pick: true },
  toll_shield_half: { icon: '🎁', short: 'Quà Biếu −50%', use: 'Dùng ngay' },
  free_flight_voucher: { icon: '✈️', short: 'Vé Máy Bay', use: 'Chọn sân bay', pick: true },
  build_discount_50: { icon: '🧱', short: 'Phiếu Xây −50%', use: 'Dùng ngay' },
  tax_amnesty_shield: { icon: '📜', short: 'Thẻ Miễn Thuế', use: 'Dùng ngay' }
};

const FX_TEXT = {
  toll_shield_half: 'Giảm 50% tiền tham quan lần tới',
  tax_amnesty_shield: 'Miễn thuế trong lượt này',
  free_flight_voucher: 'Miễn vé chuyến bay kế tiếp',
  build_discount_50: 'Giảm 50% lần xây kế tiếp'
};

const FILTERS = [
  ['free', 'Chưa có chủ'],
  ['mine', 'Của tôi'],
  ['all', 'Tất cả']
];

export function createHandBag({ state, sendAction, fmtMoney, escapeHtml, isQuizMode, isShared }) {
  const tray = document.getElementById('journey-tray');
  const modal = document.getElementById('hand-modal');
  const title = document.getElementById('hand-title');
  const body = document.getElementById('hand-body');
  const foot = document.getElementById('hand-foot');
  const backBtn = document.getElementById('btn-hand-back');
  /** ownerId: đang xem túi của ai. cardId: đang chọn đích cho thẻ nào. targetId: đích đang chọn. */
  const view = { ownerId: null, cardId: null, targetId: null, filter: 'free' };

  const me = (p) => p?.players?.find((pl) => pl.id === state.playerId);
  const defOf = (cardId) => (state.cardsCatalog.journeyItems || []).find((c) => c.id === cardId);
  const uiOf = (cardId) => CARD_UI[cardId] || { icon: '🎴', short: defOf(cardId)?.name || cardId, use: 'Dùng ngay' };

  /** Các tỉnh nâng được bằng Giấy Phép Bậc 2. */
  function stage2Targets(p) {
    const player = me(p);
    const factor = player?.fx?.includes('build_discount_50') ? 0.5 : 1;
    return state.boardGraph.nodes
      .filter((n) => {
        const own = p.ownership?.[n.id];
        return n.type === 'province' && own?.o === state.playerId && !own.m && own.s === 1;
      })
      .map((n) => ({ node: n, cost: upgradeCostOf(n, 2, state.boardGraph.meta.economy, factor) }));
  }

  /** '' nếu dùng được ngay, ngược lại là lý do. */
  function blockReason(cardId, p) {
    const player = me(p);
    if (!player || p.currentPlayerId !== state.playerId) return `Đợi tới lượt ${isShared() && player ? player.name : 'bạn'}.`;
    if (p.quiz) return 'Trả lời câu hỏi xong rồi dùng thẻ.';
    const reason = heldCardBlockReason(cardId, {
      phase: p.phase,
      inJail: player.inJail,
      cardUsed: p.cardUsed,
      active: player.fx,
      payment: p.pendingPayment
    });
    if (reason) return reason;
    if (cardId === 'remote_upgrade_stage2') {
      const targets = stage2Targets(p);
      if (!targets.length) return 'Bạn chưa có tỉnh nào ở Bậc 1 để nâng.';
      if (targets.every((t) => t.cost > player.money)) return `Chưa đủ tiền, cần ít nhất ${fmtMoney(Math.min(...targets.map((t) => t.cost)))}.`;
    }
    return '';
  }

  const canUse = (cardId, p) => state.animStage === 'idle' && !blockReason(cardId, p);

  async function useCard(cardId, params = {}, triggerBtn = null) {
    close();
    return sendAction('turn:use_card', { cardId, params }, { triggerBtn, closeDeedModal: cardId === 'tax_amnesty_shield' });
  }

  // ---------- Khay trên thanh hành động ----------
  function renderTray(p) {
    const cards = me(p)?.cards || [];
    if (!cards.length || ['WAITING', 'GAME_OVER'].includes(p?.phase)) {
      tray.innerHTML = '';
      return;
    }
    const usable = [...new Set(cards)].filter((cid) => canUse(cid, p));
    tray.innerHTML =
      `<button type="button" class="card-btn" data-hand-open>🎴 Túi thẻ (${cards.length})</button>` +
      usable
        .map((cid) => `<button type="button" class="card-btn is-usable" data-hand-card="${cid}">${uiOf(cid).icon} Dùng ${uiOf(cid).short}</button>`)
        .join('');
    tray.querySelector('[data-hand-open]').onclick = () => open();
    tray.querySelectorAll('[data-hand-card]').forEach((btn) => {
      btn.onclick = () => open(state.playerId, uiOf(btn.dataset.handCard).pick ? btn.dataset.handCard : null, btn.dataset.handCard);
    });
  }

  // ---------- Hộp Túi thẻ ----------
  function open(ownerId = state.playerId, pickCardId = null, focusCardId = null) {
    Object.assign(view, { ownerId, cardId: pickCardId, targetId: null, filter: 'free' });
    modal.classList.remove('hidden');
    refresh();
    body.scrollTop = 0;
    if (focusCardId && !pickCardId) body.querySelector(`[data-hand-item="${focusCardId}"]`)?.scrollIntoView({ block: 'nearest' });
  }

  function close() {
    modal.classList.add('hidden');
    view.cardId = null;
  }

  function refresh(p = state.patch) {
    if (modal.classList.contains('hidden')) return;
    const owner = p?.players?.find((pl) => pl.id === view.ownerId);
    if (!owner || ['WAITING', 'GAME_OVER'].includes(p.phase)) {
      close();
      return;
    }
    // Đang chọn đích mà tình thế đổi (hết lượt, đã dùng thẻ) thì quay về danh sách
    if (view.cardId && !(owner.cards.includes(view.cardId) && canUse(view.cardId, p))) view.cardId = null;
    backBtn.classList.toggle('hidden', !view.cardId);
    if (view.cardId) renderPicker(p);
    else renderList(p, owner);
  }

  function renderList(p, owner) {
    const isMine = owner.id === state.playerId;
    title.textContent = isMine && !isShared() ? 'Túi thẻ của bạn' : `Túi thẻ của ${owner.name}`;
    foot.innerHTML = '';
    const counts = new Map();
    for (const cid of owner.cards) counts.set(cid, (counts.get(cid) || 0) + 1);
    const active = (owner.fx || []).map((cid) => `<li>${FX_TEXT[cid] || escapeHtml(cid)}</li>`).join('');
    const items = [...counts]
      .map(([cid, count]) => {
        const def = defOf(cid);
        const ui = uiOf(cid);
        const reason = !isMine ? '' : state.animStage === 'idle' ? blockReason(cid, p) : 'Đợi cảnh đang diễn xong.';
        const action = !isMine
          ? ''
          : reason
            ? `<p class="hand-wait">⏳ ${escapeHtml(reason)}</p>`
            : `<button type="button" class="btn btn-primary" data-hand-use="${cid}">${ui.icon} ${ui.use}</button>`;
        return `<article class="hand-item ${isMine && !reason ? 'is-usable' : ''}" data-hand-item="${cid}">
          <h4>${ui.icon} ${escapeHtml(def?.name || cid)}${count > 1 ? ` <span class="badge-chip">×${count}</span>` : ''}</h4>
          <p>${escapeHtml(def?.desc || '')}</p>
          <p class="hand-when"><b>Dùng khi nào:</b> ${HELD_CARD_WHEN[cid] || ''}</p>
          ${action}
        </article>`;
      })
      .join('');
    body.innerHTML =
      (active ? `<div class="hand-active"><b>Đang có hiệu lực</b><ul>${active}</ul></div>` : '') +
      (items || '<p class="hand-empty">Chưa có thẻ nào. Rút được thẻ giữ tay ở ô Thẻ Hành Trình hoặc Thẻ Lễ Hội thì thẻ sẽ nằm ở đây.</p>');
    body.querySelectorAll('[data-hand-use]').forEach((btn) => {
      btn.onclick = () => {
        const cid = btn.dataset.handUse;
        if (!uiOf(cid).pick) {
          useCard(cid, {}, btn);
          return;
        }
        Object.assign(view, { cardId: cid, targetId: null, filter: 'free' });
        refresh();
        body.scrollTop = 0;
      };
    });
  }

  /** Danh sách đích của thẻ đang chọn: { id, name, note, disabled, params, confirm }. */
  function pickerRows(p) {
    const nodes = state.boardGraph.nodes;
    const player = me(p);
    const from = nodes.findIndex((n) => n.id === player.nodeId);
    const ownerNote = (n) => {
      const own = p.ownership?.[n.id];
      if (!own) return n.price ? (isQuizMode() ? 'Chưa có chủ' : `Chưa có chủ · ${fmtMoney(n.price)}`) : 'Ô chức năng';
      const name = own.o === player.id ? 'Của bạn' : `Của ${p.players.find((pl) => pl.id === own.o)?.name || 'đối thủ'}`;
      return own.m ? `${name}, đang thế chấp` : name;
    };
    if (view.cardId === 'remote_upgrade_stage2') {
      return stage2Targets(p).map(({ node, cost }) => ({
        id: node.id,
        name: node.name,
        note: `${node.stages[1].title} · ${fmtMoney(cost)}${cost > player.money ? ' · chưa đủ tiền' : ''}`,
        disabled: cost > player.money,
        params: { nodeId: node.id },
        confirm: `Nâng ${node.name} lên Bậc 2 (${fmtMoney(cost)})`
      }));
    }
    if (view.cardId === 'free_flight_voucher') {
      return nodes
        .filter((n) => n.type === 'airport')
        .map((n) => ({
          id: n.id,
          name: n.name,
          note: n.id === player.nodeId ? 'Bạn đang ở đây' : ownerNote(n),
          disabled: n.id === player.nodeId,
          params: { targetAirportId: n.id },
          confirm: `Bay tới ${n.name}`
        }));
    }
    const salary = state.boardGraph.meta.economy.passGoSalary || 200;
    return nodes
      .map((n, i) => ({ n, steps: (i - from + nodes.length) % nodes.length, wraps: i < from }))
      // Bỏ ô đang đứng và ô Lỡ Chuyến Phà (đi tới chỉ để bị đưa ra bến chờ)
      .filter(({ n, steps }) => steps > 0 && n.type !== 'go_to_jail')
      .filter(({ n }) => {
        const own = p.ownership?.[n.id];
        if (view.filter === 'free') return n.price && !own;
        return view.filter === 'all' || own?.o === player.id;
      })
      .sort((a, b) => a.steps - b.steps)
      .map(({ n, steps, wraps }) => ({
        id: n.id,
        name: n.name,
        note: `${ownerNote(n)} · ${steps} ô${wraps ? ` · qua Khởi Hành +${fmtMoney(salary)}` : ''}`,
        params: { targetNodeId: n.id },
        confirm: `Đi tới ${n.name} (${steps} ô)`
      }));
  }

  function renderPicker(p) {
    const cardId = view.cardId;
    title.textContent = `${uiOf(cardId).icon} ${defOf(cardId)?.name || uiOf(cardId).short}`;
    const rows = pickerRows(p);
    const chosen = rows.find((r) => r.id === view.targetId && !r.disabled);
    const filters = cardId === 'choose_destination'
      ? `<div class="hand-filters">${FILTERS.map(([id, label]) => `<button type="button" class="mini-btn ${view.filter === id ? 'is-on' : ''}" aria-pressed="${view.filter === id}" data-hand-filter="${id}">${label}</button>`).join('')}</div>`
      : '';
    body.innerHTML =
      filters +
      (rows.length
        ? `<div class="hand-targets">${rows
            .map((r) => `<button type="button" class="hand-target ${r.id === view.targetId ? 'is-on' : ''}" aria-pressed="${r.id === view.targetId}" data-hand-target="${r.id}" ${r.disabled ? 'disabled' : ''}><b>${escapeHtml(r.name)}</b><span>${escapeHtml(r.note)}</span></button>`)
            .join('')}</div>`
        : '<p class="hand-empty">Không có ô nào trong mục này.</p>');
    foot.innerHTML = `<button type="button" class="btn btn-primary" data-hand-confirm ${chosen ? '' : 'disabled'}>${chosen ? escapeHtml(chosen.confirm) : 'Chọn một nơi ở trên'}</button>`;
    foot.firstElementChild.onclick = (e) => chosen && useCard(cardId, chosen.params, e.currentTarget);
    body.querySelectorAll('[data-hand-filter]').forEach((btn) => {
      btn.onclick = () => {
        Object.assign(view, { filter: btn.dataset.handFilter, targetId: null });
        refresh();
        body.scrollTop = 0;
      };
    });
    body.querySelectorAll('[data-hand-target]').forEach((btn) => {
      btn.onclick = () => {
        view.targetId = btn.dataset.handTarget;
        refresh();
      };
    });
  }

  // ---------- Nút dùng thẻ ngay trên phiếu thanh toán ----------
  function payCardButton(p) {
    const cardId = { toll: 'toll_shield_half', tax: 'tax_amnesty_shield' }[p.pendingPayment?.kind];
    if (!cardId || !me(p)?.cards?.includes(cardId) || blockReason(cardId, p)) return '';
    const label = cardId === 'toll_shield_half'
      ? `🎁 Dùng Quà Biếu, còn ${fmtMoney(Math.round(p.pendingPayment.amount * 0.5))}`
      : '📜 Dùng thẻ Miễn Thuế, trả 0 đồng';
    return `<button id="btn-deed-use-card" data-card="${cardId}" class="btn btn-emerald">${label}</button>`;
  }

  document.getElementById('btn-hand-close').onclick = close;
  backBtn.onclick = () => {
    view.cardId = null;
    refresh();
  };
  modal.addEventListener('click', (e) => {
    if (e.target === modal) close();
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && !modal.classList.contains('hidden')) close();
  });

  return { renderTray, refresh, open, close, useCard, payCardButton, iconOf: (cid) => uiOf(cid).icon };
}
