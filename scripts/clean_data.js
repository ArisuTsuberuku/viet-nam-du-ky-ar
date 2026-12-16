const fs = require('fs');
const path = require('path');

const rawDataPath = path.join(__dirname, '../data_full_2.json');
const dataDir = path.join(__dirname, '../data');
const boardOutputPath = path.join(dataDir, 'board.json');
const cardsOutputPath = path.join(dataDir, 'cards.json');

// Ensure data directory exists
if (!fs.existsSync(dataDir)) {
  fs.mkdirSync(dataDir, { recursive: true });
}

// Load raw data
const rawData = JSON.parse(fs.readFileSync(rawDataPath, 'utf8'));

// 1. Extract Board Tiles (property, airport, utility)
const boardTiles = rawData.filter(item => 
  item.type === 'property' || item.type === 'airport' || item.type === 'utility'
);

// Optional: re-index board tiles id if needed or keep their clean IDs
// Let's check how many tiles we got
console.log(`Extracted Board Tiles Count: ${boardTiles.length}`);

// Save board.json
fs.writeFileSync(boardOutputPath, JSON.stringify(boardTiles, null, 2), 'utf8');
console.log(`Saved pristine board data to ${boardOutputPath}`);

// 2. Extract Cards & Clean Trash
const cards = {
  chance: [],
  chest: []
};

// Filter chest cards
const rawChest = rawData.filter(item => item.type === 'chest');
cards.chest = rawChest.map((item, index) => {
  const cleanItem = { ...item, id: index + 1 };
  return cleanItem;
});

// Filter chance cards: ONLY keep cards with "action" key (ignore/discard any with "effect" key)
const rawChance = rawData.filter(item => 
  item.type === 'chance' && item.action !== undefined && item.effect === undefined
);

cards.chance = rawChance.map((item, index) => {
  const cleanItem = { ...item, id: index + 1 };
  return cleanItem;
});

console.log(`Extracted Chance Cards Count: ${cards.chance.length}`);
console.log(`Extracted Chest Cards Count: ${cards.chest.length}`);

// Save cards.json
fs.writeFileSync(cardsOutputPath, JSON.stringify(cards, null, 2), 'utf8');
console.log(`Saved pristine cards data to ${cardsOutputPath}`);
