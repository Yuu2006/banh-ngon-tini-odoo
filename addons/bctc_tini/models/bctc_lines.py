"""Chỉ tiêu B01-DN, B02-DN và cách lấy số từ tài khoản.

Cấu trúc mã số theo Thông tư 200/2014/TT-BTC. Thông tư 99/2025/TT-BTC (hiệu lực 01/01/2026)
đổi tên B01 thành "Báo cáo tình hình tài chính" và sửa một số chỉ tiêu: muốn theo đúng TT99
thì sửa bảng dưới đây, không cần sửa phần tính.

Mỗi chỉ tiêu: (mã, tên, cấp, cách tính)
- cấp 0: tổng lớn (in đậm), 1: nhóm, 2: chi tiết.
- cách tính là ('sum', [(+1|-1, mã con), ...]) hoặc danh sách quy tắc (kiểu, tiền tố, loại trừ):
  bal     số dư Nợ - Có            nbal    số dư Có - Nợ
  debit   phát sinh Nợ trong kỳ    credit  phát sinh Có trong kỳ
  dr_partner / cr_partner  số dư Nợ / Có tính theo từng đối tác (131, 331)
  dr_acc / cr_acc          số dư Nợ / Có tính theo từng tài khoản (333, 334, 338)
  rest    tài khoản thuộc loại (chữ số đầu) chưa có trong chỉ tiêu nào
"""


def S(*codes):
    """Tổng các chỉ tiêu con; mã có dấu '-' ở đầu thì trừ."""
    return ('sum', [(-1, c[1:]) if c.startswith('-') else (1, c) for c in codes])


B01_LINES = [
    ('100', 'A. TÀI SẢN NGẮN HẠN', 0, S('110', '120', '130', '140', '150')),
    ('110', 'I. Tiền và các khoản tương đương tiền', 1, S('111', '112')),
    ('111', '1. Tiền', 2, [('bal', ['111', '112', '113'], [])]),
    ('112', '2. Các khoản tương đương tiền', 2, [('bal', ['1281'], [])]),
    ('120', 'II. Đầu tư tài chính ngắn hạn', 1, S('121', '122', '123')),
    ('121', '1. Chứng khoán kinh doanh', 2, [('bal', ['121'], [])]),
    ('122', '2. Dự phòng giảm giá chứng khoán kinh doanh', 2, [('bal', ['2291'], [])]),
    ('123', '3. Đầu tư nắm giữ đến ngày đáo hạn', 2, [('bal', ['1282', '1288'], [])]),
    ('130', 'III. Các khoản phải thu ngắn hạn', 1, S('131', '132', '136', '137', '139')),
    ('131', '1. Phải thu ngắn hạn của khách hàng', 2, [('dr_partner', ['131'], [])]),
    ('132', '2. Trả trước cho người bán ngắn hạn', 2, [('dr_partner', ['331'], [])]),
    ('136', '6. Phải thu ngắn hạn khác', 2, [('dr_acc', ['1385', '1388', '141', '244', '334', '338'], ['3387'])]),
    ('137', '7. Dự phòng phải thu ngắn hạn khó đòi', 2, [('bal', ['2293'], [])]),
    ('139', '8. Tài sản thiếu chờ xử lý', 2, [('bal', ['1381'], [])]),
    ('140', 'IV. Hàng tồn kho', 1, S('141', '149')),
    ('141', '1. Hàng tồn kho', 2, [('bal', ['151', '152', '153', '154', '155', '156', '157', '158'], [])]),
    ('149', '2. Dự phòng giảm giá hàng tồn kho', 2, [('bal', ['2294'], [])]),
    ('150', 'V. Tài sản ngắn hạn khác', 1, S('151', '152', '153', '155')),
    ('151', '1. Chi phí trả trước ngắn hạn', 2, [('bal', ['242'], [])]),
    ('152', '2. Thuế GTGT được khấu trừ', 2, [('bal', ['133'], [])]),
    ('153', '3. Thuế và các khoản khác phải thu Nhà nước', 2, [('dr_acc', ['333'], [])]),
    ('155', '5. Tài sản ngắn hạn khác', 2, [('rest', ['1'], [])]),
    ('200', 'B. TÀI SẢN DÀI HẠN', 0, S('210', '220', '230', '240', '250', '260')),
    ('210', 'I. Các khoản phải thu dài hạn', 1, []),
    ('220', 'II. Tài sản cố định', 1, S('221', '224', '227')),
    ('221', '1. Tài sản cố định hữu hình', 2, S('222', '223')),
    ('222', '- Nguyên giá', 2, [('bal', ['211'], [])]),
    ('223', '- Giá trị hao mòn lũy kế', 2, [('bal', ['2141'], [])]),
    ('224', '2. Tài sản cố định thuê tài chính', 2, S('225', '226')),
    ('225', '- Nguyên giá', 2, [('bal', ['212'], [])]),
    ('226', '- Giá trị hao mòn lũy kế', 2, [('bal', ['2142'], [])]),
    ('227', '3. Tài sản cố định vô hình', 2, S('228', '229')),
    ('228', '- Nguyên giá', 2, [('bal', ['213'], [])]),
    ('229', '- Giá trị hao mòn lũy kế', 2, [('bal', ['2143'], [])]),
    ('230', 'III. Bất động sản đầu tư', 1, [('bal', ['217', '2147'], [])]),
    ('240', 'IV. Tài sản dở dang dài hạn', 1, [('bal', ['241'], [])]),
    ('250', 'V. Đầu tư tài chính dài hạn', 1, [('bal', ['221', '222', '2281', '2288', '2292'], [])]),
    ('260', 'VI. Tài sản dài hạn khác', 1, [('bal', ['243'], []), ('rest', ['2'], [])]),
    ('270', 'TỔNG CỘNG TÀI SẢN (270 = 100 + 200)', 0, S('100', '200')),
    ('300', 'C. NỢ PHẢI TRẢ', 0, S('310', '330')),
    ('310', 'I. Nợ ngắn hạn', 1, S('311', '312', '313', '314', '315', '318', '319', '320', '321', '322')),
    ('311', '1. Phải trả người bán ngắn hạn', 2, [('cr_partner', ['331'], [])]),
    ('312', '2. Người mua trả tiền trước ngắn hạn', 2, [('cr_partner', ['131'], [])]),
    ('313', '3. Thuế và các khoản phải nộp Nhà nước', 2, [('cr_acc', ['333'], [])]),
    ('314', '4. Phải trả người lao động', 2, [('cr_acc', ['334'], [])]),
    ('315', '5. Chi phí phải trả ngắn hạn', 2, [('nbal', ['335'], [])]),
    ('318', '8. Doanh thu chưa thực hiện ngắn hạn', 2, [('nbal', ['3387'], [])]),
    ('319', '9. Phải trả ngắn hạn khác', 2, [
        ('cr_acc', ['1385', '1388', '141', '244', '338', '344'], ['3387']),
        ('rest', ['3'], []),
    ]),
    ('320', '10. Vay và nợ thuê tài chính ngắn hạn', 2, [('nbal', ['341'], [])]),
    ('321', '11. Dự phòng phải trả ngắn hạn', 2, [('nbal', ['352'], [])]),
    ('322', '12. Quỹ khen thưởng, phúc lợi', 2, [('nbal', ['353'], [])]),
    ('330', 'II. Nợ dài hạn', 1, [('nbal', ['343', '347', '356'], [])]),
    ('400', 'D. VỐN CHỦ SỞ HỮU', 0, S('410')),
    ('410', 'I. Vốn chủ sở hữu', 1, S('411', '412', '414', '418', '421')),
    ('411', '1. Vốn góp của chủ sở hữu', 2, [('nbal', ['4111'], [])]),
    ('412', '2. Thặng dư vốn cổ phần', 2, [('nbal', ['4112'], [])]),
    ('414', '4. Vốn khác của chủ sở hữu', 2, [('nbal', ['4118'], []), ('rest', ['4'], [])]),
    ('418', '8. Quỹ đầu tư phát triển', 2, [('nbal', ['414'], [])]),
    # Odoo không kết chuyển lãi lỗ vào 421: cộng thẳng kết quả các loại 5 đến 9 chưa kết chuyển.
    ('421', '11. Lợi nhuận sau thuế chưa phân phối', 2, [('nbal', ['421', '5', '6', '7', '8', '9'], [])]),
    ('440', 'TỔNG CỘNG NGUỒN VỐN (440 = 300 + 400)', 0, S('300', '400')),
]

B02_LINES = [
    ('01', '1. Doanh thu bán hàng và cung cấp dịch vụ', 1, [('credit', ['511'], [])]),
    ('02', '2. Các khoản giảm trừ doanh thu', 1, [('debit', ['511'], []), ('bal', ['521'], [])]),
    ('10', '3. Doanh thu thuần về bán hàng và cung cấp dịch vụ (10 = 01 - 02)', 0, S('01', '-02')),
    ('11', '4. Giá vốn hàng bán', 1, [('bal', ['632'], [])]),
    ('20', '5. Lợi nhuận gộp về bán hàng và cung cấp dịch vụ (20 = 10 - 11)', 0, S('10', '-11')),
    ('21', '6. Doanh thu hoạt động tài chính', 1, [('nbal', ['515'], [])]),
    ('22', '7. Chi phí tài chính', 1, [('bal', ['635'], [])]),
    ('23', '- Trong đó: Chi phí lãi vay', 2, []),
    ('25', '8. Chi phí bán hàng', 1, [('bal', ['641'], [])]),
    ('26', '9. Chi phí quản lý doanh nghiệp', 1, [('bal', ['642'], [])]),
    ('30', '10. Lợi nhuận thuần từ hoạt động kinh doanh (30 = 20 + 21 - 22 - 25 - 26)', 0,
     S('20', '21', '-22', '-25', '-26')),
    ('31', '11. Thu nhập khác', 1, [('nbal', ['711'], [])]),
    ('32', '12. Chi phí khác', 1, [('bal', ['811'], [])]),
    ('40', '13. Lợi nhuận khác (40 = 31 - 32)', 0, S('31', '-32')),
    ('50', '14. Tổng lợi nhuận kế toán trước thuế (50 = 30 + 40)', 0, S('30', '40')),
    ('51', '15. Chi phí thuế TNDN hiện hành', 1, [('bal', ['8211'], [])]),
    ('52', '16. Chi phí thuế TNDN hoãn lại', 1, [('bal', ['8212'], [])]),
    ('60', '17. Lợi nhuận sau thuế thu nhập doanh nghiệp (60 = 50 - 51 - 52)', 0, S('50', '-51', '-52')),
]

# Loại tài khoản có trong B02: dùng để báo tài khoản lãi lỗ chưa đưa vào chỉ tiêu nào.
PL_CLASSES = ('5', '6', '7', '8')
