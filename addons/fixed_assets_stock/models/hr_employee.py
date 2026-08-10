from odoo import fields, models


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    fixed_asset_location_id = fields.Many2one('stock.location', string='Asset Location', copy=False)

    def _get_fixed_asset_location(self, warehouse):
        self.ensure_one()
        if not self.fixed_asset_location_id:
            self.sudo().fixed_asset_location_id = self.env['stock.location'].sudo().create({
                'name': self.name,
                'location_id': warehouse.view_location_id.id,
                'usage': 'internal',
                'company_id': warehouse.company_id.id,
            })
        return self.fixed_asset_location_id
