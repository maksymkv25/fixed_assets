from odoo import Command, _, api, fields, models
from odoo.exceptions import UserError


class FixedAssetAssignment(models.Model):
    _inherit = 'fixed.asset.assignment'

    picking_ids = fields.One2many('stock.picking', 'fixed_asset_assignment_id', string='Transfers')
    picking_count = fields.Integer(string='Transfer Count', compute='_compute_picking_count')

    @api.depends('picking_ids')
    def _compute_picking_count(self):
        for assignment in self:
            assignment.picking_count = len(assignment.picking_ids)

    def action_issue(self):
        res = super().action_issue()
        for assignment in self:
            warehouse = assignment._get_warehouse()
            equipment = assignment.equipment_id._ensure_stock_tracking(warehouse.lot_stock_id)
            assignment._create_asset_transfer(
                equipment.current_location_id or warehouse.lot_stock_id,
                assignment.employee_id._get_fixed_asset_location(warehouse),
            )
        return res

    def action_return(self):
        res = super().action_return()
        for assignment in self:
            warehouse = assignment._get_warehouse()
            assignment._create_asset_transfer(assignment.equipment_id.current_location_id, warehouse.lot_stock_id)
        return res

    def _get_warehouse(self):
        self.ensure_one()
        company = self.equipment_id.company_id or self.env.company
        warehouse = self.env['stock.warehouse'].sudo().search([('company_id', '=', company.id)], limit=1)
        if not warehouse:
            raise UserError(_('No warehouse is configured for %s.', company.display_name))
        return warehouse

    def _create_asset_transfer(self, location, location_dest):
        self.ensure_one()
        if not location or location == location_dest:
            return self.env['stock.picking']

        equipment = self.equipment_id
        picking = self.env['stock.picking'].create({
            'picking_type_id': self._get_warehouse().int_type_id.id,
            'location_id': location.id,
            'location_dest_id': location_dest.id,
            'origin': self.name,
            'fixed_asset_assignment_id': self.id,
            'move_ids': [Command.create({
                'name': equipment.display_name,
                'product_id': equipment.product_id.id,
                'product_uom_qty': 1.0,
                'location_id': location.id,
                'location_dest_id': location_dest.id,
            })],
        })
        picking.action_confirm()
        picking.move_ids.lot_ids = equipment.lot_id
        picking.move_ids.picked = True
        picking.button_validate()
        return picking

    def action_view_pickings(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Transfers'),
            'res_model': 'stock.picking',
            'view_mode': 'list,form',
            'domain': [('fixed_asset_assignment_id', '=', self.id)],
        }
