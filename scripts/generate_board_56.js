const fs = require('fs');
const path = require('path');

const dataFull = JSON.parse(fs.readFileSync(path.join(__dirname, '../data_full.json'), 'utf8'));

const purchasableItems = dataFull.filter(item => ['property', 'airport', 'utility', 'extreme_point'].includes(item.type));
const chanceItems = dataFull.filter(item => item.type === 'chance' || item.type === 'chest');

// We have 42 purchasable items.
// Let's create a 56-tile board (indices 0 to 55).
// Corners: 0, 14, 28, 42
// Special tiles at:
// 4 (Tax Normal: 200), 7 (Chance), 11 (Chest)
// 18 (Chance), 23 (Chest)
// 33 (Chance), 38 (Tax Luxury: 1000 or 10%)
// 46 (Chest), 50 (Chance), 53 (Chest)

const specialIndices = {
  0: { id: 0, name: "Hello Việt Nam (Khởi Hành)", type: "go", salary: 2000 },
  4: { id: 4, name: "Thuế Thu Nhập", type: "tax", amount: 200 },
  7: { id: 7, name: "Cơ Hội", type: "chance" },
  11: { id: 11, name: "Khí Vận", type: "chest" },
  14: { id: 14, name: "Thăm Tù (Just Visiting)", type: "visit_jail", visitingFee: 100 },
  18: { id: 18, name: "Cơ Hội", type: "chance" },
  23: { id: 23, name: "Khí Vận", type: "chest" },
  28: { id: 28, name: "Trạm Dừng Chân (Bãi Đỗ Xe)", type: "parking" },
  33: { id: 33, name: "Cơ Hội", type: "chance" },
  38: { id: 38, name: "Thuế Siêu Sang", type: "tax_luxury", flatAmount: 1000, rate: 0.1 },
  42: { id: 42, name: "Ở Tù / Vào Tù (Go To Jail)", type: "go_to_jail" },
  46: { id: 46, name: "Khí Vận", type: "chest" },
  50: { id: 50, name: "Cơ Hội", type: "chance" },
  53: { id: 53, name: "Khí Vận", type: "chest" }
};

const board = [];
let purchasableIdx = 0;

for (let i = 0; i < 56; i++) {
  if (specialIndices[i]) {
    board.push(specialIndices[i]);
  } else {
    const item = purchasableItems[purchasableIdx++];
    if (item) {
      // Create tile copy and set id as board index i, originalId as item.id
      board.push({
        ...item,
        originalId: item.id,
        id: i
      });
    } else {
      board.push({ id: i, name: `Tile ${i}`, type: "property", price: 200, baseRent: 20 });
    }
  }
}

fs.writeFileSync(path.join(__dirname, '../data/board.json'), JSON.stringify(board, null, 2), 'utf8');
console.log(`Generated board.json with ${board.length} tiles (purchasable placed: ${purchasableIdx})`);

// Now let's format data/cards.json with actionable chance/chest cards
const formattedChance = chanceItems.map((c, idx) => {
  let action = 'money';
  let amount = 0;
  let destination = null;

  if (c.effect.includes('Nộp') || c.effect.includes('Mất') || c.effect.includes('Trả')) {
    const match = c.effect.match(/(\d+)\s*đồng/);
    if (match) amount = -parseInt(match[1], 10);
  } else if (c.effect.includes('Nhận') || c.effect.includes('Lãnh')) {
    const match = c.effect.match(/(\d+)\s*đồng/);
    if (match) amount = parseInt(match[1], 10);
  }

  if (c.effect.includes('VÀO TÙ')) {
    action = 'go_to_jail';
  } else if (c.effect.includes('KHỞI HÀNH')) {
    action = 'move_to';
    destination = 0;
  } else if (c.effect.includes('Lùi lại')) {
    action = 'move_steps';
    amount = -5;
  } else if (c.effect.includes('Tiến lên')) {
    action = 'move_steps';
    amount = 5;
  }

  return {
    id: c.id || idx + 1,
    title: c.title,
    description: c.description,
    effect: c.effect,
    action,
    amount,
    destination
  };
});

fs.writeFileSync(path.join(__dirname, '../data/cards.json'), JSON.stringify({
  chance: formattedChance.slice(0, 18),
  chest: formattedChance.slice(18)
}, null, 2), 'utf8');

console.log(`Generated cards.json with ${formattedChance.length} cards`);
