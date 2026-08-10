from odoo import api, fields, models


class MaintenanceEquipment(models.Model):
    _inherit = 'maintenance.equipment'

    product_id = fields.Many2one(
        'product.product', string='Product', domain="[('is_storable', '=', True), ('tracking', '=', 'serial')]")
    lot_id = fields.Many2one('stock.lot', string='Serial Number (Inventory)', copy=False,
                             domain="[('product_id', '=', product_id)]")
    current_location_id = fields.Many2one('stock.location', string='Current Location',
                                          related='lot_id.location_id', readonly=True)

    @api.onchange('product_id')
    def _onchange_product_id(self):
        if self.lot_id.product_id != self.product_id:
            self.lot_id = False

    def _ensure_stock_tracking(self, stock_location):
        """sudo used because there are no permission matrix"""
        self.ensure_one()
        if not self.lot_id and self.serial_no:
            self.lot_id = self.env['stock.lot'].sudo().search([
                ('name', '=', self.serial_no),
                ('company_id', 'in', (False, self.company_id.id)),
            ], limit=1)

        if self.lot_id:
            self.product_id = self.lot_id.product_id
        else:
            if not self.product_id:
                product = self.env['product.product'].sudo().search([
                    ('name', '=', self.name),
                    ('is_storable', '=', True),
                    ('tracking', '=', 'serial'),
                ], limit=1)
                self.product_id = product or self.env['product.product'].sudo().create({
                    'name': self.name,
                    'is_storable': True,
                    'tracking': 'serial',
                    'standard_price': self.cost,
                })
            self.lot_id = self.env['stock.lot'].sudo().create({
                'name': self.serial_no or self.name,
                'product_id': self.product_id.id,
                'company_id': self.company_id.id,
            })
        if not self.lot_id.quant_ids.filtered(lambda quant: quant.location_id.usage == 'internal'):
            self.env['stock.quant'].sudo()._update_available_quantity(
                self.product_id, stock_location, 1.0, lot_id=self.lot_id)
        return self
