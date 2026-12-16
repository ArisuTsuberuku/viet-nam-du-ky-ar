const fs = require('fs');
const path = require('path');

const boardPath = path.join(__dirname, '../data/board.json');
const existingData = JSON.parse(fs.readFileSync(boardPath, 'utf8'));

// Build map by existing id
const mapById = {};
existingData.forEach((item) => {
  if (typeof item.id === 'number') {
    mapById[item.id] = item;
  }
});

// 19x11 Rectangular Board Sequence (Corners at 0, 18, 28, 46)
const sequenceSpecs = [
  { tileIndex: 0, type: 'go', name: 'Khởi Hành', salary: 2000, id: 'go' },
  { tileIndex: 1, id: 1 },
  { tileIndex: 2, id: 2 },
  { tileIndex: 3, type: 'chance', name: 'Cơ Hội', id: 'chance_3' },
  { tileIndex: 4, id: 3 },
  { tileIndex: 5, id: 7 },
  { tileIndex: 6, id: 11 },
  { tileIndex: 7, id: 36 },
  { tileIndex: 8, id: 6 },
  { tileIndex: 9, id: 8 },
  { tileIndex: 10, id: 39 },
  { tileIndex: 11, id: 4 },
  { tileIndex: 12, id: 12 },
  { tileIndex: 13, type: 'chest', name: 'Khí Vận', id: 'chest_13' },
  { tileIndex: 14, id: 10 },
  { tileIndex: 15, id: 13 },
  { tileIndex: 16, type: 'tax', name: 'Thuế', amount: 200, id: 'tax_17' },
  { tileIndex: 17, id: 17 },
  { tileIndex: 18, type: 'jail', name: 'Thăm Tù', id: 'jail' }, // TOP RIGHT CORNER (Index 18)
  { tileIndex: 19, type: 'chest', name: 'Khí Vận', id: 'chest_19' },
  { tileIndex: 20, id: 9 },
  { tileIndex: 21, id: 35 },
  { tileIndex: 22, id: 15 },
  { tileIndex: 23, id: 21 },
  { tileIndex: 24, id: 41 },
  { tileIndex: 25, id: 16 },
  { tileIndex: 26, id: 18 },
  { tileIndex: 27, type: 'chance', name: 'Cơ Hội', id: 'chance_27' },
  { tileIndex: 28, type: 'parking', name: 'Bãi Đỗ Xe', id: 'parking' }, // BOTTOM RIGHT CORNER (Index 28)
  { tileIndex: 29, id: 14 },
  { tileIndex: 30, id: 20 },
  { tileIndex: 31, type: 'chest', name: 'Khí Vận', id: 'chest_31' },
  { tileIndex: 32, id: 23 },
  { tileIndex: 33, id: 19 },
  { tileIndex: 34, id: 22 },
  { tileIndex: 35, id: 37 },
  { tileIndex: 36, id: 27 },
  { tileIndex: 37, id: 26 },
  { tileIndex: 38, id: 40 },
  { tileIndex: 39, id: 25 },
  { tileIndex: 40, type: 'chance', name: 'Cơ Hội', id: 'chance_40' },
  { tileIndex: 41, id: 30 },
  { tileIndex: 42, id: 24 },
  { tileIndex: 43, id: 28 },
  { tileIndex: 44, type: 'chance', name: 'Cơ Hội', id: 'chance_45' },
  { tileIndex: 45, id: 31 },
  { tileIndex: 46, type: 'go_to_jail', name: 'Vào Tù', id: 'go_to_jail' }, // BOTTOM LEFT CORNER (Index 46)
  { tileIndex: 47, id: 42 },
  { tileIndex: 48, id: 32 },
  { tileIndex: 49, id: 38 },
  { tileIndex: 50, id: 33 },
  { tileIndex: 51, type: 'chest', name: 'Khí Vận', id: 'chest_51' },
  { tileIndex: 52, id: 29 },
  { tileIndex: 53, id: 34 },
  { tileIndex: 54, type: 'tax', name: 'Thuế Siêu Sang', amount: 1000, id: 'tax_54' },
  { tileIndex: 55, id: 5 }
];

const newBoard = sequenceSpecs.map((spec, index) => {
  if (typeof spec.id === 'number') {
    const existing = mapById[spec.id];
    if (!existing) {
      throw new Error(`Missing property with id ${spec.id} at index ${index}`);
    }
    return {
      tileIndex: index,
      ...existing
    };
  } else {
    return {
      tileIndex: index,
      id: spec.id,
      name: spec.name,
      type: spec.type,
      ...(spec.amount ? { amount: spec.amount } : {}),
      ...(spec.salary ? { salary: spec.salary } : {})
    };
  }
});

fs.writeFileSync(boardPath, JSON.stringify(newBoard, null, 2), 'utf8');
console.log(`[rebuild_board_56] Successfully rebuilt data/board.json for 19x11 board with corners at 0, 18, 28, 46. Total tiles: ${newBoard.length}`);
