const GameEngine = require('../src/GameEngine');

console.log("=========================================================================");
console.log("   BẮT ĐẦU KIỂM THỬ TỰ ĐỘNG CÁC LUẬT VIỆT NAM (ADVANCED HOUSE RULES)");
console.log("=========================================================================\n");

const engine = new GameEngine();

// Test 1: Khởi tạo bàn cờ 56 ô
console.log("--- TEST 1: KIỂM TRA BÀN CỜ 56 Ô ---");
if (engine.board.length !== 56) throw new Error(`Bàn cờ phải có đúng 56 ô, hiện có ${engine.board.length}`);
console.log("✔ Bàn cờ chuẩn 56 ô Việt Nam thành công.\n");

// Test 2: Thêm người chơi
console.log("--- TEST 2: THÊM NGƯỜI CHƠI ---");
const p1 = engine.addPlayer("p1", "Nguyễn Văn A", 15000);
const p2 = engine.addPlayer("p2", "Trần Thị B", 15000);
if (engine.players.length !== 2) throw new Error("Phải có 2 người chơi");
console.log("✔ Thêm 2 người chơi thành công.\n");

// Test 3: Mua & Cầm Cố & Siết Nợ sau 3 vòng cờ (Foreclosure after 3 laps)
console.log("--- TEST 3: CẦM CỐ & SIẾT NỢ SAU 3 VÒNG CỜ (FORECLOSURE) ---");
const tileId = 1; // Tuyên Quang
engine.buyProperty("p1", tileId);
if (engine.properties[tileId].ownerId !== "p1") throw new Error("P1 phải sở hữu Tuyên Quang");

engine.mortgageProperty("p1", tileId);
if (engine.properties[tileId].isMortgaged !== true) throw new Error("Tuyên Quang phải trong trạng thái cầm cố");
if (engine.properties[tileId].mortgagedAtLap !== 0) throw new Error("Cầm cố tại vòng 0");

// Hoàn thành vòng 1
p1.completedLaps = 1;
engine.checkForeclosures("p1");
if (engine.properties[tileId].ownerId !== "p1") throw new Error("Vòng 1 chưa bị siết nợ");

// Hoàn thành vòng 2
p1.completedLaps = 2;
engine.checkForeclosures("p1");
if (engine.properties[tileId].ownerId !== "p1") throw new Error("Vòng 2 chưa bị siết nợ");

// Hoàn thành vòng 3 -> SIẾT NỢ!
p1.completedLaps = 3;
engine.checkForeclosures("p1");
if (engine.properties[tileId].ownerId !== null) throw new Error("Vòng 3 phải bị SIẾT NỢ (ownerId = null)");
if (engine.properties[tileId].isMortgaged !== false) throw new Error("Trạng thái cầm cố được reset");
console.log("✔ Kiểm thử tự động SIẾT NỢ sau 3 vòng cờ thành công.\n");

// Test 4: Phí Thăm Tù chia đôi 50/50 (Visiting fee 100 VNĐ -> 50 Bank, 50 Prisoner)
console.log("--- TEST 4: THĂM TÙ CHIA ĐÔI PHÍ 50/50 ---");
p1.money = 10000;
p2.money = 10000;

// Gửi P1 vào tù
engine.sendToJail("p1", "Test vào tù");
if (p1.inJail !== true) throw new Error("P1 đang ở tù");

// P2 đáp xuống ô Thăm Tù (Ô 14)
p2.position = 14;
const visitResult = engine.handleTileLanded("p2", { total: 0 });
if (visitResult.type !== 'visit_jail_fee_paid') throw new Error("P2 phải trả phí thăm tù");
if (p2.money !== 10000 - 100) throw new Error(`P2 bị trừ 100 VNĐ, hiện tại ${p2.money}`);
if (p1.money !== 10000 + 50) throw new Error(`P1 nhận 50 VNĐ từ phí thăm tù, hiện tại ${p1.money}`);
console.log("✔ Kiểm thử luật THĂM TÙ chia 50/50 thành công.\n");

// Test 5: Thuế Siêu Sang 10% Tổng Tài Sản (Luxury Tax 10% Calculation)
console.log("--- TEST 5: TÍNH TỔNG TÀI SẢN & THUẾ SIÊU SANG 10% ---");
p2.money = 10000;
// P2 sở hữu ô 2 (Lào Cai giá 660) và nâng cấp 1 cấp (cost 460)
engine.properties[2] = { ownerId: "p2", level: 1, currentName: "Lào Cai + Yên Bái", isMortgaged: false };

const assetInfo = engine.calculateTotalAssetValue("p2");
console.log("Thông tin tổng tài sản P2:", assetInfo);
// Tiền mặt: 10000, Giá trị đất: 660, Nâng cấp: 460 -> Tổng: 11120
// 10% thuế = 1112 VNĐ
if (assetInfo.cash !== 10000) throw new Error("Cash = 10000");
if (assetInfo.propertiesValue !== 660) throw new Error("Properties value = 660");
if (assetInfo.upgradesValue !== 460) throw new Error("Upgrades value = 460");
if (assetInfo.totalAssets !== 11120) throw new Error("Total assets = 11120");
if (assetInfo.tenPercentTax !== 1112) throw new Error("10% tax = 1112");

engine.payLuxuryTax("p2", "percentage");
if (p2.money !== 10000 - 1112) throw new Error(`P2 sau khi nộp thuế 10% còn lại ${p2.money}`);
console.log("✔ Kiểm thử Thuế Siêu Sang 10% thành công.\n");

// Test 6: Điểm Cực (Extreme Points) & Sân Bay (Airports) Rent Multipliers
console.log("--- TEST 6: TIỀN THUÊ ĐIỂM CỰC & SÂN BAY ---");
// Ô 45 là Sân bay Đà Nẵng, Ô 47 là Tân Sơn Nhất
const airport1 = 45;
const airport2 = 47;
engine.properties[airport1] = { ownerId: "p1", level: 0, isMortgaged: false };
if (engine.calculateRent(airport1, 8) !== 70) throw new Error("1 sân bay thuê phải = 70");
engine.properties[airport2] = { ownerId: "p1", level: 0, isMortgaged: false };
if (engine.calculateRent(airport1, 8) !== 150) throw new Error("2 sân bay thuê phải = 150");

// Ô 51 là Điểm Cực Nam, Ô 52 là Điểm Cực Bắc
const extreme1 = 51;
const extreme2 = 52;
engine.properties[extreme1] = { ownerId: "p1", level: 0, isMortgaged: false };
if (engine.calculateRent(extreme1, 6) !== 10 * 6) throw new Error("1 Điểm cực x10 xúc xắc phải = 60");
engine.properties[extreme2] = { ownerId: "p1", level: 0, isMortgaged: false };
if (engine.calculateRent(extreme1, 6) !== 20 * 6) throw new Error("2 Điểm cực x20 xúc xắc phải = 120");
console.log("✔ Kiểm thử tiền thuê động Sân Bay & Điểm Cực thành công.\n");

// Test 7: Giới hạn nâng cấp (1 cấp/lượt thăm & không mua+nâng cấp cùng lúc)
console.log("--- TEST 7: GIỚI HẠN NÂNG CẤP (UPGRADE LIMITS) ---");
p1.money = 20000;
const testPropId = 3; // Thái Nguyên
engine.properties[testPropId] = { ownerId: null, level: 0, isMortgaged: false };
engine.buyProperty("p1", testPropId);

const res1 = engine.upgradeProperty("p1", testPropId);
if (res1.success !== false) throw new Error("Phải từ chối nâng cấp khi vừa mua đất cùng lượt");
console.log("✔ Kiểm tra thành công: Không thể vừa mua vừa nâng cấp cùng 1 lượt.");

// Sang lượt ghé thăm mới
p1.boughtTilesThisTurn.clear();
engine.upgradeProperty("p1", testPropId);
if (engine.properties[testPropId].level !== 1) throw new Error("Nâng cấp lên level 1 phải thành công");

const res2 = engine.upgradeProperty("p1", testPropId);
if (res2.success !== false) throw new Error("Phải từ chối nâng cấp >1 cấp/lượt");
console.log("✔ Kiểm tra thành công: Mỗi lần ghé thăm chỉ được nâng cấp tối đa 1 cấp.");
console.log("✔ Kiểm thử giới hạn nâng cấp thành công.\n");

console.log("=========================================================================");
console.log("   TẤT CẢ 7 BÀI KIỂM THỬ ADVANCED HOUSE RULES ĐỀU THÀNH CÔNG 100%!");
console.log("=========================================================================");
