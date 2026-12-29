from odoo import api, fields, models
from odoo.exceptions import UserError

CAP_HELP = "Tổng mức giảm tối đa so với giá niêm yết (giá hạng, đổi điểm, giảm tay). 0 = không giới hạn."
# Dòng âm của các chương trình này là thanh toán, không phải giảm giá.
PAYMENT_PROGRAMS = ('gift_card', 'ewallet')


class ProductPublicCategory(models.Model):
    _inherit = 'product.public.category'

    tini_max_discount = fields.Float("Giảm tối đa (%)", help=CAP_HELP)

    _tini_max_discount_range = models.Constraint(
        'CHECK(tini_max_discount BETWEEN 0 AND 100)', "Mức giảm tối đa phải từ 0 đến 100%.")


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    tini_max_discount = fields.Float(
        "Giảm tối đa (%)", help=CAP_HELP + " Để 0 thì lấy theo danh mục trên web.")

    _tini_max_discount_range = models.Constraint(
        'CHECK(tini_max_discount BETWEEN 0 AND 100)', "Mức giảm tối đa phải từ 0 đến 100%.")

    def _tini_discount_cap(self):
        """Trần của sản phẩm, nếu không đặt thì trần thấp nhất trong các danh mục web (0 = không có)."""
        self.ensure_one()
        caps = [c for c in self.public_categ_ids.mapped('tini_max_discount') if c]
        return self.tini_max_discount or min(caps, default=0)


def check_discount_cap(env, goods, order_discount):
    """goods: [(product, giá sau giảm trên dòng / giá niêm yết, thành tiền dòng)].

    Giảm trên cả đơn (đổi điểm, chiết khấu chung) được chia đều theo tỷ lệ thành tiền.
    """
    total = sum(amount for _product, _factor, amount in goods)
    share = order_discount / total if total else 0
    for product, factor, _amount in goods:
        cap = product.product_tmpl_id._tini_discount_cap()
        percent = (1 - factor * (1 - share)) * 100
        # nới 0,05 điểm % cho sai số làm tròn
        if cap and percent > cap + 0.05:
            raise UserError(env._(
                "%(product)s chỉ được giảm tối đa %(cap)s%%, đơn đang giảm %(percent)s%%.",
                product=product.display_name, cap=f"{cap:g}", percent=f"{percent:.1f}"))


def _factor(line):
    # shortcut: không tính phụ phí thuộc tính "no variant" và đổi đơn vị tính; tiệm bán theo cái,
    # Size là biến thể thật nên lst_price đã gồm phụ thu.
    listed = line.product_id.lst_price
    return line.price_unit * (1 - line.discount / 100) / listed if listed else 1


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    def _tini_check_discount_cap(self):
        for order in self:
            goods, order_discount = [], 0
            for line in order.order_line:
                if line.display_type or line.is_downpayment or line.is_delivery or not line.product_id:
                    continue
                reward = line.reward_id
                if reward.reward_type == 'product' or reward.program_id.program_type in PAYMENT_PROGRAMS:
                    continue
                if line.price_total < 0:
                    order_discount -= line.price_total
                elif line.product_uom_qty > 0:
                    goods.append((line.product_id, _factor(line), line.price_total))
            check_discount_cap(order.env, goods, order_discount)

    def action_confirm(self):
        # sudo = xác nhận sau khi khách đã trả tiền online: không chặn ở bước này
        # (đơn web đã được kiểm tra trước khi thanh toán).
        if not self.env.su:
            self._tini_check_discount_cap()
        return super().action_confirm()

    def _is_cart_ready_for_payment(self):
        if not super()._is_cart_ready_for_payment():
            return False
        try:
            self._tini_check_discount_cap()
        except UserError as error:
            self._add_blocking_alert(str(error))
            return False
        return True


class PosOrder(models.Model):
    _inherit = 'pos.order'

    def _tini_check_discount_cap(self):
        for order in self:
            down_payment = order.config_id.down_payment_product_id
            goods, order_discount = [], 0
            for line in order.lines:
                if line.refunded_orderline_id or line.product_id == down_payment:
                    continue
                reward = line.reward_id
                if reward.reward_type == 'product' or reward.program_id.program_type in PAYMENT_PROGRAMS:
                    continue
                if line.price_subtotal_incl < 0 and line.qty > 0:
                    order_discount -= line.price_subtotal_incl
                elif line.qty > 0:
                    goods.append((line.product_id, _factor(line), line.price_subtotal_incl))
            check_discount_cap(order.env, goods, order_discount)

    def action_pos_order_paid(self):
        self._tini_check_discount_cap()
        return super().action_pos_order_paid()
