from odoo import models


class ReportB01(models.AbstractModel):
    _name = 'report.bctc_tini.report_b01'
    _description = 'Báo cáo B01-DN'

    def _get_report_values(self, docids, data=None):
        return self.env['bctc.engine']._report_values('b01', data)


class ReportB02(models.AbstractModel):
    _name = 'report.bctc_tini.report_b02'
    _description = 'Báo cáo B02-DN'

    def _get_report_values(self, docids, data=None):
        return self.env['bctc.engine']._report_values('b02', data)
