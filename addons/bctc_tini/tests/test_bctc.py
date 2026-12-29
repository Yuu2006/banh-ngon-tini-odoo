from odoo import fields
from odoo.tests import TransactionCase, tagged

from ..models.bctc_engine import compute_lines
from ..models.bctc_lines import B01_LINES, B02_LINES

# (mã TK, partner, phát sinh Nợ, phát sinh Có, số dư) - bộ số cân (tổng số dư = 0)
ROWS = [
    ('1111', False, 500, 0, 500),
    ('1311', 1, 300, 0, 300),      # khách 1 nợ 300
    ('1311', 2, 0, 50, -50),       # khách 2 trả trước 50
    ('1331', False, 10, 0, 10),
    ('152', False, 200, 0, 200),
    ('1181', False, 7, 0, 7),       # TK loại 1 chưa có chỉ tiêu -> 155
    ('3311', 3, 0, 260, -260),
    ('33311', False, 0, 30, -30),
    ('3387', False, 0, 40, -40),
    ('4111', False, 0, 400, -400),
    ('511', False, 20, 420, -400),   # 20 là hàng bán bị trả lại
    ('632', False, 150, 0, 150),
    ('6428', False, 13, 0, 13),
]


@tagged('post_install', '-at_install')
class TestBctc(TransactionCase):

    def test_b01_balanced_and_split(self):
        v = compute_lines(B01_LINES, ROWS)
        self.assertEqual(v['111'], 500)
        self.assertEqual(v['131'], 300)
        self.assertEqual(v['312'], 50)
        self.assertEqual(v['141'], 200)
        self.assertEqual(v['155'], 7)
        self.assertEqual(v['311'], 260)
        self.assertEqual(v['313'], 30)
        self.assertEqual(v['318'], 40)
        self.assertEqual(v['421'], 420 - 20 - 150 - 13)
        self.assertEqual(v['270'], v['440'])

    def test_b02(self):
        v = compute_lines(B02_LINES, ROWS)
        self.assertEqual((v['01'], v['02'], v['10']), (420, 20, 400))
        self.assertEqual(v['20'], 250)
        self.assertEqual(v['30'], 237)
        self.assertEqual(v['60'], 237)

    def test_render_reports(self):
        wizard = self.env['bctc.wizard'].create({'date_from': '2026-01-01', 'date_to': fields.Date.today()})
        for report in ('b01', 'b02'):
            wizard.report = report
            values = self.env['bctc.engine']._report_values(report, wizard._data())
            self.assertTrue(all(ok for _label, _amount, ok in values['checks']), values['checks'])
            html = self.env['ir.actions.report']._render_qweb_html(wizard._report_ref(True), wizard.ids, data=wizard._data())[0]
            self.assertIn('Mã số'.encode(), html)

    def test_dashboard_built(self):
        arch = self.env.ref('bctc_tini.bctc_dashboard_view').arch_db
        self.assertIn('Doanh thu theo kênh', arch)
        self.assertNotIn('<column/>', arch)
