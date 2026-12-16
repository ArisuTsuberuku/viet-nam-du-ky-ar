const path = require('path');
const GameEngine = require('../src/GameEngine');

console.log("==========================================================================");
console.log("🚀 BẮT ĐẦU KIỂM THỬ TỰ ĐỘNG ENGINE CỜ TỶ PHÚ VIỆT NAM (15 LƯỢT ĐI)");
console.log("==========================================================================\n");

// Khởi tạo GameEngine Authoritative
const engine = new GameEngine(path.join(__dirname, '../data/board.json'));

// Thêm 2 người chơi mô phỏng
const player1 = engine.addPlayer("p1", "Nguyễn Văn Nam", 15000);
const player2 = engine.addPlayer("p2", "Trần Thị Mai", 15000);

console.log(`✅ Đã thêm người chơi 1: [${player1.name}] - Vốn ban đầu: ${player1.money.toLocaleString('vi-VN')} VNĐ`);
console.log(`✅ Đã thêm người chơi 2: [${player2.name}] - Vốn ban đầu: ${player2.money.toLocaleString('vi-VN')} VNĐ\n`);

// Chạy mô phỏng 15 lượt (xen kẽ Người chơi 1 và Người chơi 2)
for (let turn = 1; turn <= 15; turn++) {
  const currentPlayer = turn % 2 !== 0 ? player1 : player2;
  console.log(`--- [LƯỢT ${turn}] Người đi: ${currentPlayer.name} (Tài khoản: ${currentPlayer.money.toLocaleString('vi-VN')} VNĐ) ---`);

  // Thực hiện lượt đi
  const turnResult = engine.playTurn(currentPlayer.id);

  if (!turnResult.success) {
    console.log(`❌ Lỗi lượt đi: ${turnResult.message}`);
    continue;
  }

  const { dice, oldPosition, newPosition, passedGo, turnEvent } = turnResult;
  const landedTile = engine.board[newPosition];

  console.log(`🎲 Đổ xúc xắc: [${dice.die1} + ${dice.die2} = ${dice.total}] ${dice.isDouble ? '(Đổ Đôi!)' : ''}`);
  console.log(`🚶 Di chuyển từ ô ${oldPosition} -> ô ${newPosition} [${landedTile.name}]`);

  if (passedGo) {
    console.log(`🎉 Đã đi qua ô Xuất Phát (GO) -> Nhận lương 2,000 VNĐ (Tiền hiện tại: ${currentPlayer.money.toLocaleString('vi-VN')} VNĐ)`);
  }

  // Xử lý sự kiện tại ô đến
  if (turnEvent.actionType === 'pay_tax') {
    console.log(`💸 Nộp thuế [${landedTile.name}]: -${turnEvent.taxPaid.toLocaleString('vi-VN')} VNĐ`);
  } else if (turnEvent.actionType === 'paid_rent' && turnEvent.rentPaid) {
    const r = turnEvent.rentPaid;
    console.log(`🏠 Trả tiền thuê cho chủ đất [${r.ownerName}] tại [${r.tileName}]: ${r.rentAmount.toLocaleString('vi-VN')} VNĐ`);
    console.log(`   -> Số dư [${currentPlayer.name}]: ${r.payerRemainingMoney.toLocaleString('vi-VN')} VNĐ | [${r.ownerName}]: ${r.ownerNewMoney.toLocaleString('vi-VN')} VNĐ`);
  } else if (turnEvent.actionType === 'can_buy') {
    // Quyết định tự động mua đất nếu đủ tiền
    const buyResult = engine.buyProperty(currentPlayer.id, landedTile.id);
    if (buyResult.success) {
      console.log(`🏷️ MUA THÀNH CÔNG: [${buyResult.tileName}] với giá ${buyResult.pricePaid.toLocaleString('vi-VN')} VNĐ (Còn lại: ${buyResult.remainingMoney.toLocaleString('vi-VN')} VNĐ)`);
    } else {
      console.log(`⚠️ Không thể mua đất: ${buyResult.message}`);
    }
  } else {
    console.log(`ℹ️ Dừng chân tại ô [${landedTile.name}]`);
  }

  // Thử nghiệm tính năng nâng cấp landmark nếu người chơi đang sở hữu bất động sản
  const ownedProperties = Object.keys(engine.properties).filter(
    (tileId) => engine.properties[tileId].ownerId === currentPlayer.id && engine.board[tileId].type === 'property'
  );

  for (const tileIdStr of ownedProperties) {
    const tileIdNum = Number(tileIdStr);
    const tileObj = engine.board[tileIdNum];
    const propState = engine.properties[tileIdNum];

    if (propState.level < tileObj.upgrades.length) {
      const upgradeInfo = engine.upgradeProperty(currentPlayer.id, tileIdNum);
      if (upgradeInfo.success) {
        console.log(`🏗️ NÂNG CẤP LANDMARK [${tileObj.name}] lên Cấp ${upgradeInfo.newLevel}: "${upgradeInfo.newLandmarkName}"`);
        console.log(`   -> Chi phí: ${upgradeInfo.costPaid.toLocaleString('vi-VN')} VNĐ | Giá thuê mới: ${upgradeInfo.newRent.toLocaleString('vi-VN')} VNĐ`);
        break; // Mỗi lượt chỉ nâng cấp 1 công trình để dễ quan sát
      }
    }
  }

  console.log("");
}

console.log("==========================================================================");
console.log("🏁 TỔNG KẾT TÀI SẢN SAU 15 LƯỢT ĐI");
console.log("==========================================================================");
[player1, player2].forEach((p) => {
  const ownedTiles = Object.keys(engine.properties).filter((id) => engine.properties[id].ownerId === p.id);
  const totalLandmarks = ownedTiles.map((id) => {
    const st = engine.properties[id];
    return `${engine.board[id].name} (Cấp ${st.level}: ${st.currentName})`;
  });
  console.log(`👤 Người chơi: ${p.name}`);
  console.log(`   💰 Tiền mặt: ${p.money.toLocaleString('vi-VN')} VNĐ`);
  console.log(`   🗺️ Đất sở hữu (${ownedTiles.length}): ${totalLandmarks.join(' | ') || 'Chưa sở hữu'}`);
});
console.log("==========================================================================\n");
