from odoo import _, api, fields, models
from odoo.exceptions import UserError


class BctcWizard(models.TransientModel):
    _name = 'bctc.wizard'
    _description = 'Chọn kỳ báo cáo tài chính'

    company_id = fields.Many2one('res.company', required=True, default=lambda self: self.env.company)
    report = fields.Selection([
        ('b01', 'B01-DN: Báo cáo tình hình tài chính (Bảng cân đối kế toán)'),
        ('b02', 'B02-DN: Báo cáo kết quả hoạt động kinh doanh'),
    ], required=True, default='b02', string='Báo cáo')
    date_from = fields.Date('Từ ngày', required=True,
                            default=lambda self: self.env.company.compute_fiscalyear_dates(fields.Date.context_today(self))['date_from'])
    date_to = fields.Date('Đến ngày', required=True, default=fields.Date.context_today)

    @api.constrains('date_from', 'date_to')
    def _check_dates(self):
        for wiz in self:
            if wiz.date_from > wiz.date_to:
                raise UserError(_('"Từ ngày" phải trước "Đến ngày".'))

    def _data(self):
        self.ensure_one()
        return {
            'company_id': self.company_id.id,
            'date_from': fields.Date.to_string(self.date_from),
            'date_to': fields.Date.to_string(self.date_to),
        }

    def _report_ref(self, html):
        return f'bctc_tini.action_report_{self.report}{"_html" if html else ""}'

    def action_view(self):
        return self.env.ref(self._report_ref(True)).report_action(self, data=self._data(), config=False)

    def action_print(self):
        return self.env.ref(self._report_ref(False)).report_action(self, data=self._data(), config=False)
