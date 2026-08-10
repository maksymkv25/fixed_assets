from odoo import fields, models


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    fixed_asset_assignment_id = fields.Many2one('fixed.asset.assignment', string='Asset Assignment',
                                                index=True, ondelete='set null', copy=False)
