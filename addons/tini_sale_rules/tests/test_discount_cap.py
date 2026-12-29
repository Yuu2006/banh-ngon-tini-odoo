from odoo import Command
from odoo.exceptions import UserError
from odoo.tests import TransactionCase, tagged, users, new_test_user


@tagged('post_install', '-at_install')
class TestDiscountCap(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.categ = cls.env['product.public.category'].create({'name': 'Bánh kem', 'tini_max_discount': 30})
        cls.cake = cls.env['product.product'].create({
            'name': 'Cake', 'list_price': 100, 'taxes_id': False,
            'public_categ_ids': [Command.set(cls.categ.ids)],
        })
        cls.free = cls.env['product.product'].create({'name': 'Other', 'list_price': 100, 'taxes_id': False})
        cls.partner = cls.env['res.partner'].create({'name': 'Khách'})
        cls.env.user.group_ids += cls.env.ref('sales_team.group_sale_manager')

    def _order(self, *lines):
        return self.env['sale.order'].create({
            'partner_id': self.partner.id,
            'order_line': [Command.create(vals) for vals in lines],
        })

    def _line(self, product, discount=0, price=100):
        return {'product_id': product.id, 'product_uom_qty': 1, 'price_unit': price,
                'discount': discount, 'tax_ids': False}

    def test_line_discount(self):
        self._order(self._line(self.cake, discount=30))._tini_check_discount_cap()
        with self.assertRaises(UserError):
            self._order(self._line(self.cake, discount=31))._tini_check_discount_cap()
        # giảm bằng cách sửa đơn giá cũng bị chặn
        with self.assertRaises(UserError):
            self._order(self._line(self.cake, price=60))._tini_check_discount_cap()
        self._order(self._line(self.free, discount=90))._tini_check_discount_cap()

    def test_order_discount_is_added(self):
        # 25% trên dòng + 10% cả đơn = 32,5% > 30%
        order = self._order(self._line(self.cake, discount=25),
                            {'product_id': self.free.id, 'price_unit': -7.5, 'tax_ids': False})
        with self.assertRaises(UserError):
            order._tini_check_discount_cap()

    def test_product_cap_overrides_category(self):
        self.cake.product_tmpl_id.tini_max_discount = 50
        self._order(self._line(self.cake, discount=45))._tini_check_discount_cap()

    def test_confirm_is_blocked_for_users_only(self):
        order = self._order(self._line(self.cake, discount=60))
        staff = new_test_user(self.env, 'tini_staff', groups='sales_team.group_sale_manager')
        with self.assertRaises(UserError):
            order.with_user(staff).action_confirm()
        order.sudo().action_confirm()
        self.assertEqual(order.state, 'sale')

    def test_pos_order(self):
        config = self.env['pos.config'].create({'name': 'Test POS'})
        order = self.env['pos.order'].new({'config_id': config.id, 'lines': [Command.create({
            'product_id': self.cake.id, 'qty': 1, 'price_unit': 100, 'discount': 40,
            'price_subtotal': 60, 'price_subtotal_incl': 60,
        })]})
        with self.assertRaises(UserError):
            order._tini_check_discount_cap()
        order.lines.discount = 20
        order._tini_check_discount_cap()
