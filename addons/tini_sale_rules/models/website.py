from odoo import models
from odoo.http import request

from odoo.addons.website_sale.models.website import PRICELIST_SESSION_CACHE_KEY


class Website(models.Model):
    _inherit = 'website'

    def _get_and_cache_current_pricelist(self):
        # Odoo giữ bảng giá trong phiên tới khi đăng nhập lại, nên khách vừa lên hạng vẫn thấy giá cũ.
        if request and not self.env.user._is_public():
            own = self.env.user.partner_id.specific_property_product_pricelist
            if own and request.session.get(PRICELIST_SESSION_CACHE_KEY) not in (None, own.id):
                request.session.pop(PRICELIST_SESSION_CACHE_KEY)
        return super()._get_and_cache_current_pricelist()
