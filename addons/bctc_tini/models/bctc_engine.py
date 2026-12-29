from collections import defaultdict
from datetime import timedelta

from odoo import _, api, fields, models

from .bctc_lines import B01_LINES, B02_LINES, PL_CLASSES


def _match(code, prefixes, excludes=()):
    return any(code.startswith(p) for p in prefixes) and not any(code.startswith(e) for e in excludes)


def compute_lines(lines, rows):
    """Tính giá trị từng chỉ tiêu.

    rows: list of (mã TK, partner_id, phát sinh Nợ, phát sinh Có, số dư Nợ - Có).
    Trả về {mã chỉ tiêu: số tiền}.
    """
    explicit = [p for _c, _n, _l, calc in lines if isinstance(calc, list)
                for mode, prefixes, _e in calc if mode != 'rest' for p in prefixes]
    values = {}

    def rule_value(mode, prefixes, excludes):
        if mode == 'rest':
            picked = [r for r in rows if r[0][:1] in prefixes and not _match(r[0], explicit)]
            # Tài sản (loại 1, 2) lấy số dư Nợ, nguồn vốn (loại 3, 4) lấy số dư Có.
            return sum(r[4] if r[0][:1] in '12' else -r[4] for r in picked)
        picked = [r for r in rows if _match(r[0], prefixes, excludes)]
        if mode == 'bal':
            return sum(r[4] for r in picked)
        if mode == 'nbal':
            return -sum(r[4] for r in picked)
        if mode == 'debit':
            return sum(r[2] for r in picked)
        if mode == 'credit':
            return sum(r[3] for r in picked)
        key = (lambda r: r[1]) if mode.endswith('partner') else (lambda r: r[0])
        grouped = defaultdict(float)
        for r in picked:
            grouped[key(r)] += r[4]
        if mode.startswith('dr'):
            return sum(v for v in grouped.values() if v > 0)
        return -sum(v for v in grouped.values() if v < 0)

    by_code = {line[0]: line for line in lines}

    def value(code):
        if code not in values:
            calc = by_code[code][3]
            if isinstance(calc, tuple):
                values[code] = sum(sign * value(child) for sign, child in calc[1])
            else:
                values[code] = sum(rule_value(*rule) for rule in calc)
        return values[code]

    for line in lines:
        value(line[0])
    return values


class BctcEngine(models.AbstractModel):
    _name = 'bctc.engine'
    _description = 'Tính chỉ tiêu báo cáo tài chính B01, B02'

    def _rows(self, company, date_from=None, date_to=None):
        domain = [('company_id', '=', company.id), ('parent_state', '=', 'posted')]
        if date_from:
            domain.append(('date', '>=', date_from))
        if date_to:
            domain.append(('date', '<=', date_to))
        groups = self.env['account.move.line'].sudo()._read_group(
            domain, ['account_id', 'partner_id'], ['debit:sum', 'credit:sum', 'balance:sum'])
        accounts = self.env['account.account'].sudo().with_company(company)
        return [
            (accounts.browse(account.id).code or '', partner.id, debit, credit, balance)
            for account, partner, debit, credit, balance in groups
        ]

    def _report_values(self, report, data):
        company = self.env['res.company'].browse(data['company_id'])
        date_from = fields.Date.to_date(data['date_from'])
        date_to = fields.Date.to_date(data['date_to'])
        if report == 'b01':
            lines = B01_LINES
            col1 = compute_lines(lines, self._rows(company, date_to=date_to))
            col2 = compute_lines(lines, self._rows(company, date_to=date_from - timedelta(days=1)))
            headers = (_('Số cuối kỳ'), _('Số đầu kỳ'))
            checks = [(_('Tổng tài sản - Tổng nguồn vốn (phải bằng 0)'), col1['270'] - col1['440'])]
            unmapped = []
        else:
            lines = B02_LINES
            rows = self._rows(company, date_from, date_to)
            col1 = compute_lines(lines, rows)
            prev_from, prev_to = date_from.replace(year=date_from.year - 1), date_to.replace(year=date_to.year - 1)
            col2 = compute_lines(lines, self._rows(company, prev_from, prev_to))
            headers = (_('Kỳ này'), _('Cùng kỳ năm trước'))
            explicit = [p for _c, _n, _l, calc in lines if isinstance(calc, list) for _m, ps, _e in calc for p in ps]
            pl_rows = [r for r in rows if r[0][:1] in PL_CLASSES]
            unmapped = sorted({r[0] for r in pl_rows if not _match(r[0], explicit)})
            pl_result = -sum(r[4] for r in pl_rows)
            checks = [(_('Chỉ tiêu 60 - kết quả lãi lỗ trên sổ (phải bằng 0)'), col1['60'] - pl_result)]
        partner = company.partner_id
        return {
            'company': company,
            'address': ', '.join(filter(None, [partner.street, partner.street2, partner.city, partner.country_id.name])),
            'date_from': date_from,
            'date_to': date_to,
            'headers': headers,
            'lines': [
                {'code': code, 'name': name, 'level': level, 'v1': col1[code], 'v2': col2[code]}
                for code, name, level, _calc in lines
            ],
            'checks': [(label, amount, abs(amount) < 1) for label, amount in checks],
            'unmapped': unmapped,
            'fmt': self._fmt,
        }

    def _fmt(self, amount):
        """Số kiểu Việt Nam: 1.234.567, số âm trong ngoặc."""
        if not amount or abs(amount) < 0.5:
            return '-'
        text = f'{abs(amount):,.0f}'.replace(',', '.')
        return f'({text})' if amount < 0 else text

    @api.model
    def _bctc_build_dashboard(self):
        """Dựng giao diện dashboard dùng chung: board cần id số của action."""
        view = self.env.ref('bctc_tini.bctc_dashboard_view')
        act = lambda xmlid: self.env.ref(xmlid).id  # noqa: E731

        def item(action, title, mode, context, domain):
            return (f'<action name="{action}" string="{title}" view_mode="{mode}" '
                    f'context="{context}" domain="{domain}"/>')

        no_merge = "&apos;dashboard_merge_domains_contexts&apos;: False"
        posted = "(&apos;parent_state&apos;, &apos;=&apos;, &apos;posted&apos;)"
        left = ''.join([
            item(act('sale.action_order_report_all'), 'Doanh thu theo kênh (Point of Sale = quầy, Sales = đặt tại tiệm, Website = online)',
                 'pivot', "{&apos;pivot_measures&apos;: [&apos;price_subtotal&apos;], &apos;pivot_row_groupby&apos;: [&apos;team_id&apos;], "
                 "&apos;pivot_column_groupby&apos;: [&apos;date:month&apos;], " + no_merge + "}",
                 "[(&apos;state&apos;, &apos;not in&apos;, [&apos;draft&apos;, &apos;sent&apos;, &apos;cancel&apos;])]"),
            item(act('account.action_account_moves_all'), 'Lãi lỗ theo tháng (số âm là bên Có)', 'pivot',
                 "{&apos;pivot_measures&apos;: [&apos;balance&apos;], &apos;pivot_row_groupby&apos;: [&apos;account_id&apos;], "
                 "&apos;pivot_column_groupby&apos;: [&apos;date:month&apos;], " + no_merge + "}",
                 f"[{posted}, (&apos;account_id.account_type&apos;, &apos;in&apos;, [&apos;income&apos;, &apos;income_other&apos;, "
                 "&apos;expense&apos;, &apos;expense_depreciation&apos;, &apos;expense_direct_cost&apos;])]"),
            item(act('account.action_account_moves_all'), 'Công nợ chưa thanh toán theo hạn', 'pivot',
                 "{&apos;pivot_measures&apos;: [&apos;amount_residual&apos;], &apos;pivot_row_groupby&apos;: [&apos;account_id&apos;, &apos;partner_id&apos;], "
                 "&apos;pivot_column_groupby&apos;: [&apos;date_maturity:month&apos;], " + no_merge + "}",
                 f"[{posted}, (&apos;reconciled&apos;, &apos;=&apos;, False), (&apos;account_id.account_type&apos;, &apos;in&apos;, "
                 "[&apos;asset_receivable&apos;, &apos;liability_payable&apos;])]"),
        ])
        right = ''.join([
            item(act('account.action_account_moves_all'), 'Chi phí theo tháng', 'pivot',
                 "{&apos;pivot_measures&apos;: [&apos;balance&apos;], &apos;pivot_row_groupby&apos;: [&apos;account_id&apos;], "
                 "&apos;pivot_column_groupby&apos;: [&apos;date:month&apos;], " + no_merge + "}",
                 f"[{posted}, (&apos;account_id.account_type&apos;, &apos;in&apos;, [&apos;expense&apos;, &apos;expense_depreciation&apos;, "
                 "&apos;expense_direct_cost&apos;])]"),
            item(act('stock.stock_move_action'), 'Hao hụt (phiếu hủy): số lượng và giá trị', 'list',
                 "{" + no_merge + "}",
                 "[(&apos;is_scrap&apos;, &apos;=&apos;, True), (&apos;state&apos;, &apos;=&apos;, &apos;done&apos;)]"),
        ])
        view.arch_db = (
            '<form string="Dashboard tài chính quản trị" create="0" delete="0" edit="0" js_class="board">'
            f'<board style="2-1"><column>{left}</column><column>{right}</column></board></form>'
        )
