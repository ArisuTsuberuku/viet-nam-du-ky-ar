import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { GAME_PHASES, GraphGameEngineCore } from './GraphGameEngineCore.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const DEFAULT_GRAPH_PATH = path.resolve(__dirname, '../../data/board_graph.json');
const DEFAULT_CARDS_PATH = path.resolve(__dirname, '../../data/journey_cards.json');
const DEFAULT_LORE_PATH = path.resolve(__dirname, '../../data/landmarks_lore.json');

export { GAME_PHASES };

/**
 * Wrapper Node.js của GraphGameEngineCore: tự động nạp 3 file JSON trong data/ nếu không truyền tham số.
 */
export class GraphGameEngine extends GraphGameEngineCore {
  constructor(boardGraphData = null, cardsData = null, options = {}) {
    const rawGraph =
      boardGraphData || JSON.parse(fs.readFileSync(DEFAULT_GRAPH_PATH, 'utf8'));
    const rawCards =
      cardsData || JSON.parse(fs.readFileSync(DEFAULT_CARDS_PATH, 'utf8'));
    const rawLore =
      options.landmarksLore || JSON.parse(fs.readFileSync(DEFAULT_LORE_PATH, 'utf8'));
    super(rawGraph, rawCards, { ...options, landmarksLore: rawLore });
  }
}
