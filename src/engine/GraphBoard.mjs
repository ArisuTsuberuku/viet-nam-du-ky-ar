import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { GraphBoardCore } from './GraphBoardCore.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const DEFAULT_GRAPH_PATH = path.resolve(__dirname, '../../data/board_graph.json');

/**
 * Wrapper Node.js của GraphBoardCore: tự động nạp data/board_graph.json nếu không truyền sẵn object.
 */
export class GraphBoard extends GraphBoardCore {
  constructor(boardGraphData = null) {
    const raw =
      boardGraphData || JSON.parse(fs.readFileSync(DEFAULT_GRAPH_PATH, 'utf8'));
    super(raw);
  }
}
