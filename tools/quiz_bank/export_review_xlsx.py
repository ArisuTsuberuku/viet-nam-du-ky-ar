"""Xuất data/quiz_bank.json thành bảng Excel để giáo viên Lịch sử – Địa lí duyệt.
Chạy: python tools/quiz_bank/export_review_xlsx.py <tệp .xlsx đích>"""
import json, sys
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule

ROOT = Path(__file__).resolve().parents[2]
bank = json.loads((ROOT / 'data/quiz_bank.json').read_text('utf8'))
names = {n['id']: n['name'] for n in json.loads((ROOT / 'data/board_graph.json').read_text('utf8'))['nodes']}
decks = json.loads((ROOT / 'data/journey_cards.json').read_text('utf8'))
titles = {c['id']: c['title'] for d in ('chance', 'chest') for c in decks[d]}
TYPES = dict(choice='Chọn 1 đáp án', true_false='Đúng / Sai', riddle='Đoán qua gợi ý', order='Xếp thứ tự', match='Nối cặp', number='Câu số')
SUBJECT = dict(history='Lịch sử', geography='Địa lí')
HEAD = ['Mã câu', 'Môn', 'Lớp', 'Sao', 'Dạng câu', 'Câu hỏi', 'A', 'B', 'C', 'D', 'Đáp án', 'Giải thích', 'GV duyệt', 'Góp ý sửa']
WIDTH = [15, 10, 6, 6, 15, 52, 25, 25, 25, 25, 8, 46, 11, 34]
thin = Side(style='thin', color='D0D7DE'); border = Border(thin, thin, thin, thin)
wrap = Alignment(wrap_text=True, vertical='top'); center = Alignment(horizontal='center', vertical='top')

def sheet(wb, title, first_head, first_width, rows):
    ws = wb.create_sheet(title)
    ws.append([first_head] + HEAD)
    for cell in ws[1]:
        cell.font = Font(name='Arial', size=10, bold=True, color='FFFFFF'); cell.fill = PatternFill('solid', fgColor='1F5C57')
        cell.alignment = Alignment(wrap_text=True, vertical='center', horizontal='center'); cell.border = border
    for i, w in enumerate([first_width] + WIDTH): ws.column_dimensions[chr(65 + i)].width = w
    for label, q in rows:
        opts = q['options'] + [''] * (4 - len(q['options']))
        text = '\n'.join([q['question']] + q.get('lines', []))
        ws.append([label, q['id'], SUBJECT.get(q.get('subject'), 'Sử – Địa'), q['grade'], q['star'], TYPES[q['type']], text, *opts, 'ABCD'[q['answerIndex']], q['explanation'], None, None])
        r = ws.max_row
        for cell in ws[r]:
            cell.font = Font(name='Arial', size=10); cell.alignment = center if cell.column in (4, 5, 12, 14) else wrap; cell.border = border
        right = ws.cell(r, 8 + q['answerIndex']); right.fill = PatternFill('solid', fgColor='DDF3E4'); right.font = Font(name='Arial', size=10, bold=True)
        lines = max(sum(-(-max(len(s), 1) // 50) for s in text.split('\n')), -(-len(q['explanation']) // 44), *(-(-len(o) // 23) for o in opts))
        ws.row_dimensions[r].height = 14 * max(lines, 1) + 4
    dv = DataValidation(type='list', formula1='"Đạt,Cần sửa,Bỏ"', allow_blank=True); ws.add_data_validation(dv); dv.add(f'N2:N{ws.max_row}')
    for word, color in (('Đạt', 'C6EFCE'), ('Cần sửa', 'FFEB9C'), ('Bỏ', 'FFC7CE')):
        ws.conditional_formatting.add(f'N2:N{ws.max_row}', FormulaRule(formula=[f'$N2="{word}"'], fill=PatternFill('solid', bgColor=color)))
    ws.freeze_panes = 'C2'; ws.auto_filter.ref = f'A1:O{ws.max_row}'
    ws.page_setup.orientation = 'landscape'; ws.page_setup.paperSize = 9; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True; ws.print_title_rows = '1:1'
    return ws

wb = Workbook(); guide = wb.active; guide.title = 'Tổng hợp'
provinces = [k for k in bank['tiles'] if len(bank['tiles'][k]['questions']) == 12]
others = [k for k in bank['tiles'] if k not in provinces]
tabs = [
    ('34 tỉnh, thành', sheet(wb, '34 tỉnh, thành', 'Tỉnh, thành', 15, [(names[k], q) for k in provinces for q in bank['tiles'][k]['questions']])),
    ('Sân bay, điểm cực', sheet(wb, 'Sân bay, điểm cực', 'Ô đất', 18, [(names[k], q) for k in others for q in bank['tiles'][k]['questions']])),
    ('Theo bài học', sheet(wb, 'Theo bài học', 'Bài (cần đối chiếu SGK)', 12, [('Bài ' + q['lesson'] if q['lesson'].isdigit() else q['lesson'], q) for q in bank['lessons']])),
    ('Câu của thẻ', sheet(wb, 'Câu của thẻ', 'Tên thẻ', 24, [(titles[k], q) for k, q in bank['cards'].items()])),
]
facts = wb.create_sheet('Thẻ tư liệu'); facts.append(['Ô đất', 'Tư liệu người chơi được đọc trước khi trả lời', 'GV duyệt', 'Góp ý sửa'])
for k, t in bank['tiles'].items():
    for f in t['facts']: facts.append([names[k], f, None, None])
for i, w in enumerate([20, 100, 12, 40]): facts.column_dimensions['ABCD'[i]].width = w
for row in facts.iter_rows():
    for c in row:
        head = c.row == 1; c.border = border; c.alignment = wrap
        c.font = Font(name='Arial', size=10, bold=head, color='FFFFFF' if head else '000000')
        if head: c.fill = PatternFill('solid', fgColor='1F5C57')
dv = DataValidation(type='list', formula1='"Đạt,Cần sửa,Bỏ"', allow_blank=True); facts.add_data_validation(dv); dv.add(f'C2:C{facts.max_row}')
facts.freeze_panes = 'A2'; facts.auto_filter.ref = f'A1:D{facts.max_row}'

guide.append(['Bộ câu hỏi Lịch sử – Địa lí, Việt Nam Du Ký AR']); guide.append(['Bản nháp chờ giáo viên Lịch sử – Địa lí duyệt. Chọn Đạt, Cần sửa hoặc Bỏ ở cột “GV duyệt”.']); guide.append([])
guide.append(['Trang', 'Số câu', 'Lịch sử', 'Địa lí', '1 sao', '2 sao', '3 sao', 'Đã duyệt', 'Đạt', 'Cần sửa', 'Bỏ'])
start = guide.max_row + 1
for title, ws in tabs:
    n = ws.max_row; p = f"'{title}'!"
    guide.append([title, f'=COUNTA({p}B2:B{n})', f'=COUNTIF({p}C2:C{n},"Lịch sử")', f'=COUNTIF({p}C2:C{n},"Địa lí")', *[f'=COUNTIF({p}E2:E{n},{s})' for s in (1, 2, 3)],
                  f'=COUNTA({p}N2:N{n})', *[f'=COUNTIF({p}N2:N{n},"{w}")' for w in ('Đạt', 'Cần sửa', 'Bỏ')]])
end = guide.max_row; guide.append(['Cộng'] + [f'=SUM({c}{start}:{c}{end})' for c in 'BCDEFGHIJK'])
guide.append([])
for a, b in [('1 sao', 'Nhớ, nhận ra. Khi chơi: thay 10 Xu.'), ('2 sao', 'Hiểu, giải thích, so sánh. Khi chơi: thay 50 Xu.'), ('3 sao', 'Vận dụng, suy luận, tính toán. Khi chơi: thay 100 Xu.'),
             ('Ô màu xanh', 'Phương án đúng.'), ('Cần chú ý', 'Số thứ tự bài ở trang “Theo bài học” và cột Lớp là ước lượng, cần đối chiếu với sách trường đang dùng.')]: guide.append([a, b])
for row in guide.iter_rows():
    for c in row: c.font = Font(name='Arial', size=10)
guide['A1'].font = Font(name='Arial', size=14, bold=True)
for r in (start - 1, end + 1):
    for c in guide[r]:
        c.font = Font(name='Arial', size=10, bold=True, color='FFFFFF' if r < start else '000000'); c.border = border
        if r < start: c.fill = PatternFill('solid', fgColor='1F5C57')
for r in range(end + 3, guide.max_row + 1): guide.cell(r, 1).font = Font(name='Arial', size=10, bold=True)
guide.column_dimensions['A'].width = 22
for c in 'BCDEFGHIJK': guide.column_dimensions[c].width = 11
for ws in (guide, facts):
    ws.page_setup.orientation = 'landscape'; ws.page_setup.paperSize = 9; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
wb.save(sys.argv[1]); print(sys.argv[1], [(t, w.max_row - 1) for t, w in tabs])
