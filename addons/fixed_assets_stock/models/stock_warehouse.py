from odoo import api, models


class StockWarehouse(models.Model):
    _inherit = 'stock.warehouse'

    @api.model
    def _activate_internal_transfers(self):
        self.with_context(active_test=True).search([]).int_type_id.active = True
