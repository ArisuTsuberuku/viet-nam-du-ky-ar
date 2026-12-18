export const LEGACY_NODE_ID_MAP = Object.freeze({
  nha_tu_con_dao: 'ben_pha_cho_gio',
  vao_tu: 'lo_chuyen_pha'
});

export function migrateNodeId(nodeId) {
  if (!nodeId || typeof nodeId !== 'string') return nodeId;
  return LEGACY_NODE_ID_MAP[nodeId] || nodeId;
}

/**
 * Lớp GraphBoardCore quản lý dữ liệu tĩnh của Sa bàn Đồ thị Đa nhánh (thuần ES Module, chạy được cả trình duyệt & Node.js).
 * Chỉ đọc dữ liệu thuần từ JSON object được truyền vào (Pure Data-Driven), không hardcode tên tỉnh hay giá trị kinh tế.
 */
export class GraphBoardCore {
  constructor(boardGraphData) {
    if (!boardGraphData || !Array.isArray(boardGraphData.nodes) || !boardGraphData.meta) {
      throw new Error('Dữ liệu board_graph.json không hợp lệ: thiếu meta hoặc nodes.');
    }

    this.meta = structuredClone(boardGraphData.meta);
    this.nodes = structuredClone(boardGraphData.nodes);
    this.nodeMap = new Map(this.nodes.map((node) => [node.id, node]));
    this.clusterMap = new Map();

    for (const node of this.nodes) {
      if (node.cluster) {
        if (!this.clusterMap.has(node.cluster)) {
          this.clusterMap.set(node.cluster, []);
        }
        this.clusterMap.get(node.cluster).push(node);
      }
    }
  }

  getMeta() {
    return this.meta;
  }

  getEconomy() {
    return this.meta.economy;
  }

  getAllNodes() {
    return this.nodes;
  }

  getNode(nodeId) {
    const resolvedId = migrateNodeId(nodeId);
    return this.nodeMap.get(resolvedId) || this.nodeMap.get(nodeId) || null;
  }

  getNextNodes(nodeId) {
    const node = this.getNode(nodeId);
    if (!node) return [];
    return node.nextNodes.map((id) => this.getNode(id)).filter(Boolean);
  }

  isJunction(nodeId) {
    const node = this.getNode(nodeId);
    return Boolean(node && (node.isJunction || node.nextNodes.length > 1));
  }

  getClusterNodes(clusterId) {
    return this.clusterMap.get(clusterId) || [];
  }

  getNodesByType(type) {
    return this.nodes.filter((n) => n.type === type);
  }

  getNodesByTrait(trait) {
    return this.nodes.filter((n) => n.trait === trait);
  }

  getStartNodeId() {
    const goNode = this.nodes.find((n) => n.type === 'go');
    if (!goNode) {
      throw new Error('Đồ thị thiếu node Khởi Hành (type: "go").');
    }
    return goNode.id;
  }

  /**
   * Kiểm tra toàn vẹn cấu trúc đồ thị (không ngõ cụt, liên thông mạnh với Khởi Hành).
   */
  validateIntegrity() {
    const startId = this.getStartNodeId();
    const reverseAdj = new Map(this.nodes.map((n) => [n.id, []]));

    for (const n of this.nodes) {
      if (!Array.isArray(n.nextNodes) || n.nextNodes.length === 0) {
        throw new Error(`Node "${n.id}" bị ngõ cụt (nextNodes rỗng).`);
      }
      for (const nextId of n.nextNodes) {
        if (!this.nodeMap.has(nextId)) {
          throw new Error(`Node "${n.id}" nối tới đích không tồn tại: "${nextId}".`);
        }
        reverseAdj.get(nextId).push(n.id);
      }
    }

    const forward = new Set([startId]);
    const q1 = [startId];
    while (q1.length > 0) {
      const cur = q1.shift();
      for (const nxt of this.getNode(cur).nextNodes) {
        if (!forward.has(nxt)) {
          forward.add(nxt);
          q1.push(nxt);
        }
      }
    }

    const backward = new Set([startId]);
    const q2 = [startId];
    while (q2.length > 0) {
      const cur = q2.shift();
      for (const prev of reverseAdj.get(cur)) {
        if (!backward.has(prev)) {
          backward.add(prev);
          q2.push(prev);
        }
      }
    }

    return {
      totalNodes: this.nodes.length,
      provinces: this.getNodesByType('province').length,
      extremePoints: this.getNodesByType('extreme_point').length,
      airports: this.getNodesByType('airport').length,
      stronglyConnected:
        forward.size === this.nodes.length && backward.size === this.nodes.length
    };
  }
}
