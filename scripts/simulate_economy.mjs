import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT_DIR = path.resolve(__dirname, '..');

const GRAPH_PATH = path.join(ROOT_DIR, 'data', 'board_graph.json');
const CARDS_PATH = path.join(ROOT_DIR, 'data', 'journey_cards.json');
const LEGACY_PATH = path.join(ROOT_DIR, 'archive', 'data', 'board.json');

const graph = JSON.parse(fs.readFileSync(GRAPH_PATH, 'utf8'));
const cardsData = JSON.parse(fs.readFileSync(CARDS_PATH, 'utf8'));
const legacyBoard = JSON.parse(fs.readFileSync(LEGACY_PATH, 'utf8'));

const nodeById = new Map(graph.nodes.map((n) => [n.id, n]));
const nodeIndexById = new Map(graph.nodes.map((n, idx) => [n.id, idx]));
const clusterMembersMap = new Map();
for (const n of graph.nodes) {
  if (n.type === 'province' && n.cluster) {
    if (!clusterMembersMap.has(n.cluster)) clusterMembersMap.set(n.cluster, []);
    clusterMembersMap.get(n.cluster).push(n);
  }
}

const eco = graph.meta.economy;
const diceCfg = graph.meta.dice;
const seasons = graph.meta.calendarSeasons || [];
const JAIL_NODE_ID = graph.nodes.find((n) => n.type === 'jail')?.id || 'ben_pha_cho_gio';

// ============================================================================
// 1. KIỂM ĐỊNH TOÀN VẸN ĐỒ THỊ 56 Ô & BỘ THẺ V4.1
// ============================================================================
function assertGraphIntegrity() {
  assert.equal(graph.nodes.length, graph.meta.totalNodes, `Tổng node phải bằng ${graph.meta.totalNodes}`);
  assert.equal(graph.nodes.length, 56, 'Bàn cờ v4.1 phải có đúng 56 ô');
  assert.equal((cardsData.journeyItems || []).length, 7, 'Phải có đúng 7 thẻ đặc biệt');
  assert.equal((cardsData.chance || []).length, 20, 'Phải có đúng 20 Thẻ Hành Trình');
  assert.equal((cardsData.chest || []).length, 20, 'Phải có đúng 20 Thẻ Lễ Hội');

  const provinces = graph.nodes.filter((n) => n.type === 'province');
  const extremePoints = graph.nodes.filter((n) => n.type === 'extreme_point');
  const airports = graph.nodes.filter((n) => n.type === 'airport');
  const functionalNodes = graph.nodes.filter((n) =>
    ['go', 'jail', 'parking', 'go_to_jail', 'chance', 'chest', 'tax'].includes(n.type)
  );

  const legacyProvinces = new Set(
    legacyBoard.filter((t) => t.type === 'property').map((t) => t.name.trim())
  );
  const graphProvinces = new Set(provinces.map((p) => p.name.trim()));

  assert.equal(provinces.length, 34, 'Phải có đúng 34 tỉnh thành');
  for (const name of legacyProvinces) {
    assert.ok(graphProvinces.has(name), `Thiếu tỉnh "${name}" so với bản gốc`);
  }
  assert.equal(extremePoints.length, 4, 'Phải có đúng 4 ô Điểm Cực giữa cạnh');
  assert.equal(airports.length, 4, 'Phải có đúng 4 ô Sân bay');
  assert.equal(functionalNodes.length, 14, 'Phải có đúng 14 ô góc & ô chức năng an toàn');

  const clusterCounts = {};
  for (const p of provinces) {
    assert.ok(graph.meta.clusters[p.cluster], `Cụm màu không hợp lệ: ${p.cluster}`);
    assert.equal(p.stages.length, 3, `Tỉnh ${p.id} phải có đúng 3 cấp địa danh`);
    assert.ok(p.baseToll > 0, `Tỉnh ${p.id} phải có baseToll Stage 0 > 0`);
    assert.ok(p.stages[0].upgradeCost > 0, `Stage 1 của ${p.id} phải có phí nâng cấp > 0`);
    assert.equal(p.stages[2].isLockedWonder, true, `Stage 3 của ${p.id} phải khóa độc quyền`);
    clusterCounts[p.cluster] = (clusterCounts[p.cluster] || 0) + 1;
  }
  for (const [cid, cmeta] of Object.entries(graph.meta.clusters)) {
    assert.equal(clusterCounts[cid], cmeta.size, `Cụm ${cid} phải có ${cmeta.size} tỉnh`);
  }

  const reverseAdj = new Map(graph.nodes.map((n) => [n.id, []]));
  for (const n of graph.nodes) {
    assert.ok(Array.isArray(n.nextNodes) && n.nextNodes.length >= 1, `Node ${n.id} bị ngõ cụt`);
    for (const target of n.nextNodes) {
      assert.ok(nodeById.has(target), `Node ${n.id} nối tới node không tồn tại: ${target}`);
      reverseAdj.get(target).push(n.id);
    }
  }

  const forwardVisited = new Set(['go_khoi_hanh']);
  const q1 = ['go_khoi_hanh'];
  while (q1.length) {
    const cur = q1.shift();
    for (const nxt of nodeById.get(cur).nextNodes) {
      if (!forwardVisited.has(nxt)) {
        forwardVisited.add(nxt);
        q1.push(nxt);
      }
    }
  }
  assert.equal(forwardVisited.size, graph.nodes.length, 'Từ Khởi Hành phải đi tới được 56/56 node');

  const backwardVisited = new Set(['go_khoi_hanh']);
  const q2 = ['go_khoi_hanh'];
  while (q2.length) {
    const cur = q2.shift();
    for (const prev of reverseAdj.get(cur)) {
      if (!backwardVisited.has(prev)) {
        backwardVisited.add(prev);
        q2.push(prev);
      }
    }
  }
  assert.equal(backwardVisited.size, graph.nodes.length, 'Mọi node 56/56 đều phải quay về được Khởi Hành');

  return {
    totalNodes: graph.nodes.length,
    provinces: provinces.length,
    extremePoints: extremePoints.length,
    airports: airports.length,
    functionalNodes: functionalNodes.length,
    clusters: Object.keys(graph.meta.clusters).length
  };
}

// ============================================================================
// 2. PRNG CỐ ĐỊNH & TRỐNG ĐỒNG 14 Ô (V4.1)
// ============================================================================
function createRng(seed) {
  let a = seed >>> 0;
  return function rand() {
    let t = (a += 0x6d2b79f5);
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const SEGMENTS = diceCfg.segments || [12, 5, 9, 6, 11, 7, 4, 8, 6, 10, 7, 8, 5, 3];
const DOUBLE_SLOTS = new Set(diceCfg.doubleSlots || [0, 3]);
const JAIL_BREAK_SLOT = typeof diceCfg.jailBreakSlot === 'number' ? diceCfg.jailBreakSlot : 0;

function spinBronzeDrumV4(rng) {
  const slotIndex = Math.floor(rng() * SEGMENTS.length);
  return {
    slotIndex,
    steps: Number(SEGMENTS[slotIndex]) || 7,
    isDouble: DOUBLE_SLOTS.has(slotIndex),
    isJailBreak: slotIndex === JAIL_BREAK_SLOT
  };
}

// ============================================================================
// 3. MÔ PHỎNG VÁN ĐẤU V4.1 (VỐN 1.500K ĐỀU + BÙ THẺ ĐI SAU + NÂNG S1 QUA GO)
// ============================================================================
const BOT_PROFILES = [
  { name: 'Chiến lược A', cashReserveBuy: 80, cashReserveUp: 110, bidRatio: 0.9, buildAggro: 0.72 },
  { name: 'Chiến lược B', cashReserveBuy: 90, cashReserveUp: 100, bidRatio: 0.85, buildAggro: 0.75 },
  { name: 'Chiến lược C', cashReserveBuy: 70, cashReserveUp: 120, bidRatio: 0.95, buildAggro: 0.68 },
  { name: 'Chiến lược D', cashReserveBuy: 85, cashReserveUp: 105, bidRatio: 0.88, buildAggro: 0.74 }
];

function getSeasonForMonth(month) {
  return seasons.find((s) => Array.isArray(s.months) && s.months.includes(month)) || {
    id: 'spring',
    weather: 'sunny',
    focusRegion: 'bac',
    focusTrait: 'highland_pass',
    bonusMult: 1.0
  };
}

function countOwnedExtreme(playerId, ownership, onlyActive = false) {
  let c = 0;
  for (const id of ['cuc_nam', 'cuc_tay', 'cuc_bac', 'cuc_dong']) {
    const st = ownership[id];
    if (st && st.ownerId === playerId && (!onlyActive || !st.mortgaged)) c++;
  }
  return c;
}

function calcUpgradeCost(node, nextStage, discount = 1) {
  const raw = node.stages[nextStage - 1].upgradeCost;
  let cost = node.trait === 'mekong_orchard'
    ? Math.round((raw * (1 - (eco.mekongUpgradeDiscount || 0.2))) / 5) * 5
    : raw;
  return Math.max(5, Math.round((cost * discount) / 5) * 5);
}

function getTollAmount(node, ownership, month, rollSteps = 7) {
  const st = ownership[node.id];
  if (!st || st.mortgaged) return 0;

  if (node.type === 'extreme_point') {
    const cnt = Math.max(1, countOwnedExtreme(st.ownerId, ownership, true));
    const mult = eco.extremePointRollMultiplierPerOwned || 10;
    return cnt * mult * Math.max(3, rollSteps || 7);
  }
  if (node.type === 'airport') {
    let airCount = 0;
    for (const aid of ['sb_tan_son_nhat', 'sb_cam_ranh', 'sb_noi_bai', 'sb_da_nang']) {
      const ast = ownership[aid];
      if (ast && ast.ownerId === st.ownerId && !ast.mortgaged) airCount++;
    }
    const scale = eco.airportTolls || [0, 25, 50, 100, 200];
    return scale[Math.min(Math.max(1, airCount), scale.length - 1)];
  }
  if (node.type !== 'province') return 0;

  const members = clusterMembersMap.get(node.cluster) || [];
  const hasFullCluster = members.length > 0 && members.every(
    (m) => ownership[m.id]?.ownerId === st.ownerId && !ownership[m.id]?.mortgaged
  );

  let toll = st.stage <= 0 ? (node.baseToll || 10) : node.stages[st.stage - 1].toll;
  if (hasFullCluster) {
    toll = Math.round(toll * (st.stage <= 0 ? 2.0 : (eco.fullClusterRentMultiplier || 1.5)));
  }

  if (node.trait === 'mekong_orchard') {
    let mk = 0;
    for (const n of graph.nodes) {
      if (n.trait === 'mekong_orchard' && ownership[n.id]?.ownerId === st.ownerId && !ownership[n.id]?.mortgaged) {
        mk++;
      }
    }
    if (mk > 1) {
      toll = Math.round(toll * (1 + (mk - 1) * (eco.mekongChainBonusPerProvince || 0.2)));
    }
  } else {
    const season = getSeasonForMonth(month);
    const traitMatch = !season.focusTrait || season.focusTrait === node.trait;
    const regionMatch = !season.focusRegion || season.focusRegion === node.region;
    if (season.bonusMult && season.bonusMult !== 1 && (traitMatch || regionMatch)) {
      if (season.id === 'summer' || season.id === 'autumn') {
        if (node.trait === 'coastal_heritage') toll = Math.round(toll * season.bonusMult);
      } else if (season.id === 'spring' || season.id === 'winter') {
        if (node.trait === 'highland_pass' || (season.focusRegion && node.region === season.focusRegion)) {
          toll = Math.round(toll * season.bonusMult);
        }
      }
    }
  }
  return toll;
}

function applyPassGo(player, ownership) {
  player.laps++;
  player.completedLapStepsSum += player.stepsSinceGo;
  player.stepsSinceGo = 0;

  let exportBonus = 0;
  let extCount = 0;
  for (const n of graph.nodes) {
    const st = ownership[n.id];
    if (st && st.ownerId === player.id && !st.mortgaged) {
      if (n.trait === 'industrial_border') exportBonus += eco.industrialExportBonusPerProvince || 20;
      if (n.type === 'extreme_point') extCount++;
    }
  }
  player.money += (eco.passGoSalary || 200) + exportBonus + extCount * (eco.extremePointPassGoBonus || 25);
}

function grantHeldCard(player, cardId, rng) {
  const maxHand = eco.highlandCardMaxHand || 4;
  if (player.cards.length >= maxHand) {
    player.money += eco.highlandOverflowBonus || 30;
    return;
  }
  const list = cardsData.journeyItems || [];
  const chosen = cardId || list[Math.floor(rng() * list.length)]?.id;
  if (chosen) player.cards.push(chosen);
}

// Qua Khởi Hành: CHỈ nâng Stage 0 -> Stage 1 (mất tiền) hoặc Skip
function tryPassGoStage1Upgrade(player, ownership) {
  const maxStage = eco.remoteUpgradeMaxStageOnGo || 1;
  let bestNode = null;
  let bestCost = 0;
  for (const n of graph.nodes) {
    if (n.type !== 'province') continue;
    const st = ownership[n.id];
    if (!st || st.ownerId !== player.id || st.mortgaged || st.stage >= maxStage) continue;
    const cost = calcUpgradeCost(n, st.stage + 1, player.upgradeDiscount);
    if (player.money >= cost + player.profile.cashReserveUp && (!bestNode || n.price > bestNode.price)) {
      bestNode = n;
      bestCost = cost;
    }
  }
  if (!bestNode) return false;
  player.money -= bestCost;
  player.upgradeDiscount = 1;
  ownership[bestNode.id].stage += 1;
  ownership[bestNode.id].invested += bestCost;
  return true;
}

// Thẻ Cơ Hội remote_upgrade_stage2: CHỈ nâng từ xa Stage 1 -> Stage 2 (trả tiền)
function tryChanceStage2Upgrade(player, ownership) {
  let bestNode = null;
  let bestCost = 0;
  for (const n of graph.nodes) {
    if (n.type !== 'province') continue;
    const st = ownership[n.id];
    if (!st || st.ownerId !== player.id || st.mortgaged || st.stage !== 1) continue;
    const cost = calcUpgradeCost(n, 2, player.upgradeDiscount);
    if (player.money >= cost + player.profile.cashReserveUp && (!bestNode || n.price > bestNode.price)) {
      bestNode = n;
      bestCost = cost;
    }
  }
  if (!bestNode) return false;
  player.money -= bestCost;
  player.upgradeDiscount = 1;
  ownership[bestNode.id].stage = 2;
  ownership[bestNode.id].invested += bestCost;
  return true;
}

function runAuction(node, players, ownership) {
  let bestBidder = null;
  let secondMax = 0;
  let topMax = 0;

  for (const pl of players) {
    if (pl.bankrupt) continue;
    const limit = Math.min(pl.money - 60, Math.round(node.price * pl.profile.bidRatio));
    if (limit >= 10 && limit > topMax) {
      secondMax = topMax;
      topMax = limit;
      bestBidder = pl;
    } else if (limit >= 10 && limit > secondMax) {
      secondMax = limit;
    }
  }

  if (!bestBidder || topMax < 10) return;
  const minInc = eco.auctionMinIncrement || 10;
  const winPrice = Math.min(topMax, Math.max(minInc, Math.ceil((secondMax + minInc) / 10) * 10));
  if (bestBidder.money < winPrice) return;

  bestBidder.money -= winPrice;
  ownership[node.id] = {
    ownerId: bestBidder.id,
    stage: node.type === 'province' ? 0 : 1,
    mortgaged: false,
    invested: winPrice
  };
}

function liquidateIfNeeded(player, ownership, creditorId = null, players) {
  let guard = 0;
  while (player.money < 0 && guard < 120) {
    guard++;
    const upgradeds = Object.keys(ownership)
      .filter((nid) => ownership[nid].ownerId === player.id && nodeById.get(nid)?.type === 'province' && ownership[nid].stage > 0)
      .sort((a, b) => ownership[a].stage - ownership[b].stage);
    if (upgradeds.length > 0) {
      const nid = upgradeds[0];
      const st = ownership[nid];
      const sDef = nodeById.get(nid).stages[st.stage - 1];
      player.money += Math.round((sDef.upgradeCost || 0) * (eco.landmarkSellRefundRatio || 0.5));
      st.stage -= 1;
      continue;
    }
    const mortgageables = Object.keys(ownership)
      .filter((nid) => ownership[nid].ownerId === player.id && !ownership[nid].mortgaged)
      .sort((a, b) => (nodeById.get(a)?.price || 0) - (nodeById.get(b)?.price || 0));
    if (mortgageables.length > 0) {
      const nid = mortgageables[0];
      ownership[nid].mortgaged = true;
      player.money += Math.round((nodeById.get(nid)?.price || 0) * (eco.mortgageRatio || 0.5));
      continue;
    }
    break;
  }

  if (player.money < 0) {
    player.bankrupt = true;
    const creditor = creditorId !== null ? players[creditorId] : null;
    const validCreditor = creditor && !creditor.bankrupt && creditor.id !== player.id;
    for (const nid of Object.keys(ownership)) {
      if (ownership[nid].ownerId !== player.id) continue;
      if (validCreditor) {
        ownership[nid].ownerId = creditor.id;
        ownership[nid].stage = nodeById.get(nid)?.type === 'province' ? 0 : 1;
      } else {
        delete ownership[nid];
      }
    }
    player.money = 0;
  }
}

function checkWinner(players, ownership, forceMaxRound = false) {
  const alive = players.filter((p) => !p.bankrupt);
  if (alive.length === 1) return { winnerId: alive[0].id, reason: 'bankruptcy' };

  for (const p of alive) {
    if (countOwnedExtreme(p.id, ownership, false) >= (eco.extremePointsToWin || 4)) {
      return { winnerId: p.id, reason: '4_extreme_points' };
    }
    const regs = new Set();
    let wonders = 0;
    for (const n of graph.nodes) {
      if (n.type === 'province' && ownership[n.id]?.ownerId === p.id && ownership[n.id].stage === 3) {
        wonders++;
        regs.add(n.region);
      }
    }
    if (wonders >= (eco.wondersToWin || 5) && regs.size === 3) {
      return { winnerId: p.id, reason: 'wonder_ambassador' };
    }
    let fullClusters = 0;
    for (const members of clusterMembersMap.values()) {
      if (members.length > 0 && members.every((m) => ownership[m.id]?.ownerId === p.id)) fullClusters++;
    }
    if (fullClusters >= (eco.clustersToWin || 2)) return { winnerId: p.id, reason: '2_full_clusters' };
  }

  if (forceMaxRound) {
    let best = alive[0];
    let bestScore = -Infinity;
    for (const p of alive) {
      let assetVal = 0;
      let heritagePoints = 0;
      let ext = 0;
      for (const n of graph.nodes) {
        const st = ownership[n.id];
        if (st && st.ownerId === p.id) {
          assetVal += st.mortgaged ? Math.round((n.price || 0) * 0.5) : (n.price || 0);
          if (n.type === 'extreme_point') ext++;
          if (n.type === 'province') {
            for (let s = 1; s <= st.stage; s++) assetVal += n.stages[s - 1].upgradeCost;
            if (st.stage === 3) heritagePoints += n.stages[2].heritagePoints || 1;
          }
        }
      }
      const score =
        p.money +
        assetVal +
        heritagePoints * (eco.heritagePointScoreWeight || 250) +
        ext * (eco.extremePointScoreWeight || 180);
      if (score > bestScore) {
        bestScore = score;
        best = p;
      }
    }
    return { winnerId: best.id, reason: 'max_rounds_score' };
  }
  return null;
}

function applyCard(p, card, ownership, players, month, state, rng, depth = 0) {
  if (card.action === 'go_to_jail') {
    p.nodeId = JAIL_NODE_ID;
    p.inJail = true;
    p.jailTurns = 0;
    p.consecutiveDoubles = 0;
    p.bonusTurnPending = false;
    return;
  }
  if (card.action === 'grant_held_card') {
    grantHeldCard(p, card.heldCardId, rng);
    return;
  }
  if (card.action === 'jump_to_go_with_card') {
    p.nodeId = 'go_khoi_hanh';
    applyPassGo(p, ownership);
    tryPassGoStage1Upgrade(p, ownership);
    return;
  }
  if (card.action === 'jump_to_node' || card.action === 'move_relative') {
    const curIdx = nodeIndexById.get(p.nodeId) || 0;
    let targetId = card.targetNodeId;
    if (card.action === 'move_relative') {
      const nxt = (((curIdx + (card.steps || -3)) % 56) + 56) % 56;
      targetId = graph.nodes[nxt].id;
    } else {
      const tIdx = nodeIndexById.get(targetId) ?? -1;
      if (tIdx !== -1 && tIdx < curIdx) applyPassGo(p, ownership);
    }
    if (nodeById.has(targetId)) p.nodeId = targetId;
    if (depth < 1) resolveLanding(p, ownership, players, month, state, rng, depth + 1);
    return;
  }

  if (card.action === 'money') p.money += card.amount;
  else if (card.action === 'pay_to_pot') {
    p.money -= card.amount;
    state.festivalPot += card.amount;
  } else if (card.action === 'weather_bonus') {
    state.weather = card.weather || state.weather;
    p.money += card.amount || 0;
  } else if (card.action === 'collect_from_each') {
    for (const op of players) {
      if (op.id !== p.id && !op.bankrupt) {
        op.money -= card.amount;
        p.money += card.amount;
        if (op.money < 0) liquidateIfNeeded(op, ownership, p.id, players);
      }
    }
  } else if (card.action === 'pay_each_player') {
    for (const op of players) {
      if (op.id !== p.id && !op.bankrupt) {
        p.money -= card.amount;
        op.money += card.amount;
      }
    }
  } else if (card.action === 'pay_per_province_to_pot') {
    let owned = 0;
    for (const n of graph.nodes) if (n.type === 'province' && ownership[n.id]?.ownerId === p.id) owned++;
    const fee = owned * card.amount;
    p.money -= fee;
    state.festivalPot += fee;
  } else if (card.action === 'repair_per_landmark') {
    let fee = 0;
    for (const n of graph.nodes) {
      const st = ownership[n.id];
      if (!st || st.ownerId !== p.id || n.type !== 'province') continue;
      if (st.stage === 1 || st.stage === 2) fee += st.stage * (card.landmarkCost || 20);
      else if (st.stage === 3) fee += card.wonderCost || 80;
    }
    p.money -= fee;
    state.festivalPot += fee;
  } else if (card.action === 'bonus_per_upgraded_province') {
    let cnt = 0;
    for (const n of graph.nodes) {
      if (n.type === 'province' && ownership[n.id]?.ownerId === p.id && ownership[n.id].stage >= 2) cnt++;
    }
    p.money += cnt * card.amount;
  } else if (card.action === 'claim_festival_pot_share') {
    const share = Math.max(card.minAmount || 60, Math.round(state.festivalPot * (card.ratio || 0.4)));
    const take = Math.min(state.festivalPot, share);
    state.festivalPot -= take;
    p.money += Math.max(card.minAmount || 60, take);
  }
}

function resolveLanding(p, ownership, players, month, state, rng, depth = 0, rollSteps = 7) {
  const node = nodeById.get(p.nodeId);
  if (node.type === 'go_to_jail') {
    p.nodeId = JAIL_NODE_ID;
    p.inJail = true;
    p.jailTurns = 0;
    p.consecutiveDoubles = 0;
    p.bonusTurnPending = false;
    return;
  }
  if (node.type === 'jail' || node.type === 'go') return;

  if (node.type === 'parking') {
    p.money += state.festivalPot;
    state.festivalPot = 0;
    return;
  }
  if (node.type === 'tax') {
    if (p.hasTaxShield) {
      p.hasTaxShield = false;
      return;
    }
    const taxAmt = node.taxAmount ?? 100;
    p.money -= taxAmt;
    state.festivalPot += taxAmt;
    if (p.money < 0) liquidateIfNeeded(p, ownership, null, players);
    return;
  }
  if (node.type === 'chance' || node.type === 'chest') {
    const deck = node.type === 'chance' ? cardsData.chance : cardsData.chest;
    const card = deck[Math.floor(rng() * deck.length)];
    applyCard(p, card, ownership, players, month, state, rng, depth);
    if (p.money < 0 && !p.bankrupt) liquidateIfNeeded(p, ownership, null, players);
    return;
  }

  const st = ownership[node.id];
  if (!st) {
    if (p.money >= (node.price || 0) + p.profile.cashReserveBuy) {
      p.money -= node.price;
      ownership[node.id] = {
        ownerId: p.id,
        stage: node.type === 'province' ? 0 : 1,
        mortgaged: false,
        invested: node.price
      };
    } else {
      runAuction(node, players, ownership);
    }
    if (!ownership[node.id]) return;
  }

  const curSt = ownership[node.id];
  if (curSt.ownerId === p.id) {
    if (node.type === 'province' && curSt.stage < 3 && !curSt.mortgaged) {
      const nextStage = curSt.stage + 1;
      const cost = calcUpgradeCost(node, nextStage, p.upgradeDiscount);
      if (p.money >= cost + p.profile.cashReserveUp && rng() < p.profile.buildAggro) {
        p.money -= cost;
        p.upgradeDiscount = 1;
        curSt.stage = nextStage;
        curSt.invested += cost;
        if (node.trait === 'highland_pass' && nextStage === 3) grantHeldCard(p, null, rng);
      }
    }
  } else if (!curSt.mortgaged) {
    let toll = getTollAmount(node, ownership, month, rollSteps);
    if (p.hasHalfToll) {
      toll = Math.round(toll * 0.5);
      p.hasHalfToll = false;
    }
    const owner = players[curSt.ownerId];
    p.money -= toll;
    if (owner && !owner.bankrupt) owner.money += toll;
    if (p.money < 0) liquidateIfNeeded(p, ownership, curSt.ownerId, players);

    if (!p.bankrupt && node.type === 'province' && curSt.stage < 3 && p.money > 0) {
      const tkPrice = Math.round((Math.max(node.price, curSt.invested || 0) * (eco.takeoverMultiplier || 1.75)) / 5) * 5;
      if (p.money >= tkPrice + 350 && rng() < 0.25) {
        p.money -= tkPrice;
        if (owner && !owner.bankrupt) owner.money += tkPrice;
        curSt.ownerId = p.id;
        curSt.invested = tkPrice;
      }
    }
  }

  // Bay sân bay mới v4.2: chỉ sân bay đã sở hữu mới mở bay; chủ bay 0đ/nửa giá, khách trả theo khoảng cách; KHÔNG +200k GO
  if (!p.bankrupt && node.type === 'airport' && node.flightTargets?.length && curSt && !curSt.mortgaged) {
    const targetId = node.flightTargets[Math.floor(rng() * node.flightTargets.length)];
    const curIdx = nodeIndexById.get(node.id) ?? 0;
    const tgtIdx = nodeIndexById.get(targetId) ?? 0;
    const dist = (tgtIdx - curIdx + 56) % 56 || 56;
    const baseFare = Math.max(eco.airportMinFare || 40, Math.round((dist * (eco.airportFarePerTile || 5)) / 10) * 10);
    const tgtSt = ownership[targetId];
    let fare = baseFare;
    let recId = curSt.ownerId;
    if (p.hasFreeFlight) {
      fare = 0;
      recId = null;
    } else if (curSt.ownerId === p.id) {
      if (tgtSt && tgtSt.ownerId === p.id && !tgtSt.mortgaged) {
        fare = 0;
        recId = null;
      } else {
        fare = Math.max(10, Math.ceil((baseFare * (eco.airportOwnerDiscountToOther ?? 0.5)) / 10) * 10);
        recId = tgtSt && !tgtSt.mortgaged && tgtSt.ownerId !== p.id ? tgtSt.ownerId : null;
      }
    }
    if (p.money >= fare + 320 && rng() < 0.28) {
      if (p.hasFreeFlight) p.hasFreeFlight = false;
      p.money -= fare;
      if (recId !== null && players[recId] && !players[recId].bankrupt) {
        players[recId].money += fare;
      }
      p.nodeId = targetId;
    }
  }
}

function runSingleGame(gameIdx, rng) {
  const startProfileOffset = gameIdx % 4;
  // Quay chọn số đi đầu giống thực tế: mỗi ván 4 người chơi quay Trống Đồng chọn thứ tự ngồi #1..#4
  const rolledSeats = [0, 1, 2, 3].map((pid) => ({
    pid,
    roll: spinBronzeDrumV4(rng).steps,
    tie: rng()
  }));
  rolledSeats.sort((a, b) => (b.roll - a.roll) || (b.tie - a.tie) || (a.pid - b.pid));

  const playersBySeat = rolledSeats.map((r, turnIdx) => ({
    id: r.pid,
    turnOrderIdx: turnIdx,
    profile: BOT_PROFILES[(r.pid + startProfileOffset) % 4],
    nodeId: 'go_khoi_hanh',
    money: eco.initialMoney || 1500,
    cards: [],
    laps: 0,
    stepsMoved: 0,
    stepsSinceGo: 0,
    completedLapStepsSum: 0,
    inJail: false,
    jailTurns: 0,
    consecutiveDoubles: 0,
    bonusTurnPending: false,
    upgradeDiscount: 1,
    hasFreeFlight: false,
    hasHalfToll: false,
    hasTaxShield: false,
    bankrupt: false
  }));

  const players = [];
  for (const p of playersBySeat) players[p.id] = p;
  const turnOrderList = playersBySeat;

  const ownership = {};
  const state = { festivalPot: eco.festivalPotInitial || 100, weather: 'sunny' };
  let round = 0;
  let winner = null;
  const maxRounds = eco.maxRounds || 24;

  while (round < maxRounds && !winner) {
    round += 1;
    const month = ((round - 1) % 12) + 1;

    for (let seat = 0; seat < 4; seat++) {
      const p = turnOrderList[seat];
      if (p.bankrupt) continue;

      let playAgain = true;
      let bonusTurns = 0;
      while (playAgain && bonusTurns < 3 && !p.bankrupt && !winner) {
        playAgain = false;
        bonusTurns++;

        // Dùng thẻ thụ động chiến thuật trước khi quay
        if (!p.inJail) {
          if (p.cards.includes('build_discount_50')) {
            p.cards.splice(p.cards.indexOf('build_discount_50'), 1);
            p.upgradeDiscount = 0.5;
          }
          if (p.cards.includes('tax_amnesty_shield')) {
            p.cards.splice(p.cards.indexOf('tax_amnesty_shield'), 1);
            p.hasTaxShield = true;
            if (state.weather === 'storm') p.money += 50;
          }
          if (p.cards.includes('toll_shield_half') && Object.keys(ownership).length >= 10) {
            p.cards.splice(p.cards.indexOf('toll_shield_half'), 1);
            p.hasHalfToll = true;
          }
          if (p.cards.includes('remote_upgrade_stage2')) {
            if (tryChanceStage2Upgrade(p, ownership)) {
              p.cards.splice(p.cards.indexOf('remote_upgrade_stage2'), 1);
            }
          }
        }

        // Thẻ chọn đích đến / vé bay 0 đồng
        let usedMobilityCard = false;
        if (!p.inJail && p.cards.includes('choose_destination') && p.money >= 220) {
          const ownS2 = graph.nodes.find((n) => n.type === 'province' && ownership[n.id]?.ownerId === p.id && ownership[n.id].stage === 2 && !ownership[n.id].mortgaged);
          const unowned = graph.nodes.filter((n) => n.type === 'province' && !ownership[n.id]);
          const target = ownS2 || (unowned.length > 0 ? unowned[Math.floor(rng() * unowned.length)] : null);
          if (target) {
            p.cards.splice(p.cards.indexOf('choose_destination'), 1);
            usedMobilityCard = true;
            const curIdx = nodeIndexById.get(p.nodeId) || 0;
            const tgtIdx = nodeIndexById.get(target.id) || 0;
            let sCount = tgtIdx - curIdx;
            if (sCount <= 0) sCount += 56;
            p.stepsSinceGo += sCount;
            const crossedGo = tgtIdx <= curIdx;
            if (crossedGo) applyPassGo(p, ownership);
            p.nodeId = target.id;
            resolveLanding(p, ownership, players, month, state, rng);
            if (!p.bankrupt && crossedGo) tryPassGoStage1Upgrade(p, ownership);
          }
        } else if (!p.inJail && p.cards.includes('free_flight_voucher')) {
          const unownedAir = ['sb_tan_son_nhat', 'sb_cam_ranh', 'sb_noi_bai', 'sb_da_nang'].find((aid) => !ownership[aid]);
          if (unownedAir && p.money >= 280) {
            p.cards.splice(p.cards.indexOf('free_flight_voucher'), 1);
            usedMobilityCard = true;
            p.nodeId = unownedAir;
            resolveLanding(p, ownership, players, month, state, rng, 0, 7);
          }
        }

        if (!usedMobilityCard) {
          if (p.inJail) {
            if (p.cards.includes('get_out_of_jail_free')) {
              p.cards.splice(p.cards.indexOf('get_out_of_jail_free'), 1);
              p.inJail = false;
              p.jailTurns = 0;
            } else if (p.money >= 260) {
              p.money -= eco.jailBailFee || 50;
              state.festivalPot += eco.jailBailFee || 50;
              p.inJail = false;
              p.jailTurns = 0;
            }
          }

          const spin = spinBronzeDrumV4(rng);

          if (p.inJail) {
            if (spin.isJailBreak) {
              p.inJail = false;
              p.jailTurns = 0;
              p.consecutiveDoubles = 0;
            } else {
              p.jailTurns += 1;
              if (p.jailTurns >= (eco.maxJailTurns || 3)) {
                p.money -= eco.jailBailFee || 50;
                state.festivalPot += eco.jailBailFee || 50;
                p.inJail = false;
                p.jailTurns = 0;
                if (p.money < 0) {
                  liquidateIfNeeded(p, ownership, null, players);
                  winner = checkWinner(players, ownership, false);
                  p.hasTaxShield = false;
                  continue;
                }
              } else {
                p.hasTaxShield = false;
                continue;
              }
            }
          } else {
            if (spin.isDouble) {
              p.consecutiveDoubles += 1;
              if (p.consecutiveDoubles >= (eco.maxConsecutiveDoublesBeforeJail || 3)) {
                p.nodeId = JAIL_NODE_ID;
                p.inJail = true;
                p.jailTurns = 0;
                p.consecutiveDoubles = 0;
                p.bonusTurnPending = false;
                p.hasTaxShield = false;
                continue;
              }
              p.bonusTurnPending = true;
            } else {
              p.consecutiveDoubles = 0;
              p.bonusTurnPending = false;
            }
          }

          let passedGo = false;
          for (let s = 0; s < spin.steps; s++) {
            const cur = nodeById.get(p.nodeId);
            const nxt = cur.nextNodes[0];
            p.nodeId = nxt;
            p.stepsMoved++;
            p.stepsSinceGo++;
            if (nxt === 'go_khoi_hanh') {
              passedGo = true;
              applyPassGo(p, ownership);
            }
          }

          resolveLanding(p, ownership, players, month, state, rng, 0, spin.steps);

          if (!p.bankrupt && passedGo) {
            for (let u = 0; u < (eco.remoteUpgradeAllowanceOnGo || 1); u++) {
              tryPassGoStage1Upgrade(p, ownership);
            }
          }
        }

        p.hasTaxShield = false;
        winner = checkWinner(players, ownership, false);
        if (!winner && !p.bankrupt && p.bonusTurnPending) {
          p.bonusTurnPending = false;
          playAgain = true;
        }
      }
      if (winner) break;
    }
  }

  if (!winner) winner = checkWinner(players, ownership, true);

  let provincesOwnedS0Plus = 0;
  let modelsS1Plus = 0;
  let wondersS3 = 0;
  for (const n of graph.nodes) {
    if (n.type === 'province' && ownership[n.id]) {
      provincesOwnedS0Plus++;
      if (ownership[n.id].stage >= 1) modelsS1Plus++;
      if (ownership[n.id].stage === 3) wondersS3++;
    }
  }

  let sumStepsPerLap = 0;
  let lapCount = 0;
  for (const p of players) {
    if (p.laps > 0) {
      sumStepsPerLap += p.completedLapStepsSum / p.laps;
      lapCount++;
    }
  }

  return {
    winnerId: winner.winnerId,
    winnerTurnOrderIdx: players[winner.winnerId].turnOrderIdx,
    winReason: winner.reason,
    rounds: round,
    provincesOwnedS0Plus,
    modelsS1Plus,
    wondersS3,
    avgStepsPerLap: lapCount > 0 ? sumStepsPerLap / lapCount : 56
  };
}

function runSimulation(totalGames = 10000) {
  const rng = createRng(20261215);
  const winsBySeat = [0, 0, 0, 0];
  const winsByTurnOrder = [0, 0, 0, 0];
  const winReasons = {};
  let sumRounds = 0;
  let sumStepsPerLap = 0;
  let sumOpened = 0;
  let sumModels = 0;
  let sumWonders = 0;

  for (let i = 0; i < totalGames; i++) {
    const res = runSingleGame(i, rng);
    winsBySeat[res.winnerId]++;
    winsByTurnOrder[res.winnerTurnOrderIdx]++;
    winReasons[res.winReason] = (winReasons[res.winReason] || 0) + 1;
    sumRounds += res.rounds;
    sumStepsPerLap += res.avgStepsPerLap;
    sumOpened += res.provincesOwnedS0Plus;
    sumModels += res.modelsS1Plus;
    sumWonders += res.wondersS3;
  }

  const winRates = winsBySeat.map((w) => (w / totalGames) * 100);
  const turnOrderRates = winsByTurnOrder.map((w) => (w / totalGames) * 100);
  return {
    totalGames,
    avgRounds: sumRounds / totalGames,
    avgStepsPerLap: sumStepsPerLap / totalGames,
    avgOpened: sumOpened / totalGames,
    avgModels: sumModels / totalGames,
    avgWonders: sumWonders / totalGames,
    winRates,
    turnOrderRates,
    maxWinRate: Math.max(...winRates),
    minWinRate: Math.min(...winRates),
    winReasons
  };
}

// ============================================================================
// 4. CHẠY KIỂM ĐỊNH & 4 CỔNG GATE-1 (V4.1.1 · 56 Ô · 1.500 XU ĐỒNG ĐỀU + QUAY CHỌN LƯỢT)
// ============================================================================
const integrity = assertGraphIntegrity();
console.log('=== [1] KIỂM ĐỊNH TOÀN VẸN ĐỒ THỊ 56 Ô & BỘ THẺ V4.1.1 ===');
console.log(
  `PASS: ${integrity.totalNodes} Nodes | ${integrity.provinces} Tỉnh | ${integrity.extremePoints} Điểm Cực | ${integrity.airports} Sân bay | ${integrity.functionalNodes} Ô góc & chức năng | ${integrity.clusters} Cụm màu | 7 thẻ đặc biệt + 40 Thẻ Hành Trình / Lễ Hội.`
);

const sim = runSimulation(10000);
const spread = sim.maxWinRate - sim.minWinRate;
console.log('\n=== [2] MÔ PHỎNG MONTE CARLO 10.000 VÁN (V4.1.1 · QUAY SỐ CHỌN NGƯỜI ĐI ĐẦU) ===');
console.log(`- Chu kỳ trung bình 1 vòng:         ${sim.avgStepsPerLap.toFixed(2)} bước (Ngưỡng: 44.0 - 58.0)`);
console.log(`- Thời lượng trung bình 1 ván:      ${sim.avgRounds.toFixed(2)} vòng/ván (Ngưỡng: 12.0 - 24.5)`);
console.log(`- Trung bình tỉnh đã mua (S0+):     ${sim.avgOpened.toFixed(2)} / 34 tỉnh (Ngưỡng: >= 22.0)`);
console.log(`- Trung bình địa danh đã xây (S1+): ${sim.avgModels.toFixed(2)} tỉnh`);
console.log(`- Trung bình Kỳ quan (Stage 3):     ${sim.avgWonders.toFixed(2)} kỳ quan`);
console.log(`- Chênh lệch 4 người chơi (khi quay lượt): ${spread.toFixed(2)}% (Ngưỡng: <= 6.0%)`);
BOT_PROFILES.forEach((_, idx) => {
  console.log(`  + Người chơi #${idx + 1}: ${sim.winRates[idx].toFixed(2)}%`);
});
console.log('- Tham chiếu theo thứ tự lượt (#1->#4 sau quay số):', sim.turnOrderRates.map((x) => `${x.toFixed(2)}%`).join(' / '));
console.log('- Phân bố điều kiện thắng:', sim.winReasons);

const gateChecks = [
  { name: 'Chu kỳ 1 vòng bàn 56 ô (44.0 - 58.0 bước)', ok: sim.avgStepsPerLap >= 44.0 && sim.avgStepsPerLap <= 58.0 },
  { name: 'Thời lượng trung bình (12.0 - 24.5 vòng/ván)', ok: sim.avgRounds >= 12.0 && sim.avgRounds <= 24.5 },
  { name: 'Mật độ sở hữu sa bàn (>= 22.0 tỉnh S0+)', ok: sim.avgOpened >= 22.0 },
  { name: 'Cân bằng 4 ghế ngồi (chênh lệch <= 6.0%)', ok: spread <= 6.0 }
];

console.log('\n=== [3] KIỂM TRA 4 CỔNG GATE-1 ===');
let allPass = true;
for (const g of gateChecks) {
  console.log(`${g.ok ? 'PASS' : 'FAIL'} - ${g.name}`);
  if (!g.ok) allPass = false;
}

if (!allPass) {
  console.error('\n[Gate-1] CHƯA ĐẠT ĐỦ CHỈ TIÊU!');
  process.exit(1);
}
console.log('\n[Gate-1] MỌI CHỈ TIÊU ĐỀU ĐẠT 100%!');
