/**
 * Luật "lúc nào dùng được" của 7 Thẻ giữ tay, dùng chung cho máy chủ và giao diện
 * để nút trên màn hình luôn khớp với luật.
 */

/** Các pha trong lượt của mình mà quân cờ đang đứng yên và không nợ khoản nào. */
const FREE_PHASES = ['PRE_ROLL', 'LAND_RESOLVE', 'AIRPORT_CHOICE', 'REMOTE_UPGRADE', 'TURN_END'];

const HELD_CARD_PHASES = {
  get_out_of_jail_free: ['PRE_ROLL', 'TURN_END'],
  choose_destination: FREE_PHASES,
  free_flight_voucher: FREE_PHASES,
  remote_upgrade_stage2: FREE_PHASES,
  build_discount_50: FREE_PHASES,
  toll_shield_half: ['PRE_ROLL', 'PAYMENT_DUE'],
  tax_amnesty_shield: ['PRE_ROLL', 'PAYMENT_DUE']
};

/** Thẻ mạnh: mỗi lượt chỉ dùng một lá, để không đi liền nhiều chặng. */
export const BIG_HELD_CARDS = ['choose_destination', 'free_flight_voucher', 'remote_upgrade_stage2'];

/** Lời nhắc dùng lúc nào, hiện trong Túi thẻ. */
export const HELD_CARD_WHEN = {
  get_out_of_jail_free: 'Khi đang chờ ở Bến Phà Chờ Gió, tới lượt bạn.',
  choose_destination: 'Bất kỳ lúc nào trong lượt của bạn, kể cả vừa rút được.',
  free_flight_voucher: 'Bất kỳ lúc nào trong lượt của bạn, kể cả vừa rút được.',
  remote_upgrade_stage2: 'Bất kỳ lúc nào trong lượt của bạn, khi có tỉnh ở Bậc 1.',
  build_discount_50: 'Bất kỳ lúc nào trong lượt của bạn, giảm cho lần xây kế tiếp.',
  toll_shield_half: 'Trước khi quay, hoặc khi phiếu tiền tham quan hiện lên.',
  tax_amnesty_shield: 'Trước khi quay, hoặc khi phiếu thuế hiện lên.'
};

/** Giá xây một bậc sau ưu đãi vùng miền và phiếu trợ giá, làm tròn 5 Xu. */
export function upgradeCostOf(node, nextStage, eco = {}, discountFactor = 1) {
  let cost = node.stages[nextStage - 1].upgradeCost;
  if (node.trait === 'mekong_orchard') {
    cost = Math.round((cost * (1 - (eco.mekongUpgradeDiscount || 0.2))) / 5) * 5;
  }
  return Math.max(5, Math.round((cost * discountFactor) / 5) * 5);
}

/**
 * Vì sao lúc này chưa dùng được thẻ. Trả về '' nghĩa là dùng được.
 * @param {string} cardId
 * @param {{phase: string, inJail?: boolean, cardUsed?: boolean, active?: string[], payment?: {kind?: string, consumeHalfToll?: boolean}|null}} ctx
 */
export function heldCardBlockReason(cardId, { phase, inJail = false, cardUsed = false, active = [], payment = null }) {
  const phases = HELD_CARD_PHASES[cardId];
  if (!phases) return 'Loại thẻ không tồn tại.';

  if (cardId === 'get_out_of_jail_free') {
    if (!inJail) return 'Bạn chỉ dùng được Vé Ưu Tiên Qua Phà khi đang chờ ở Bến Phà Chờ Gió.';
  } else if (inJail) {
    return 'Đang chờ phà tại Bến Phà Chờ Gió, cần lên phà trước khi dùng thẻ này.';
  }

  if (phase === 'PAYMENT_DUE') {
    const kind = { toll_shield_half: 'toll', tax_amnesty_shield: 'tax' }[cardId];
    if (!kind) return 'Hãy trả xong phiếu thanh toán rồi dùng thẻ này.';
    if (payment?.kind !== kind) {
      return kind === 'toll' ? 'Thẻ này chỉ giảm tiền tham quan, không giảm thuế.' : 'Thẻ này chỉ miễn thuế, không miễn tiền tham quan.';
    }
    if (payment.consumeHalfToll) return 'Phiếu này đã được giảm một nửa rồi.';
    return '';
  }
  if (!phases.includes(phase)) {
    return cardId === 'toll_shield_half' || cardId === 'tax_amnesty_shield'
      ? 'Giữ lại, dùng khi phiếu thanh toán hiện lên hoặc trước khi quay ở lượt sau.'
      : 'Chưa dùng được ở bước này.';
  }
  if (active.includes(cardId)) return 'Bạn đã bật một thẻ như vậy rồi, đợi dùng xong hãy bật tiếp.';
  if (cardUsed && BIG_HELD_CARDS.includes(cardId)) return 'Mỗi lượt chỉ dùng được 1 thẻ đi lại hoặc nâng cấp từ xa.';
  return '';
}
