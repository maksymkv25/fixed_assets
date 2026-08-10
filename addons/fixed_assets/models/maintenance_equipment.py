from odoo import _, api, fields, models
from odoo.exceptions import UserError


class MaintenanceEquipment(models.Model):
    _inherit = 'maintenance.equipment'

    assignment_ids = fields.One2many(
        'fixed.asset.assignment', 'equipment_id', string='Assignment History')
    assignment_count = fields.Integer(
        string='Assignment Count', compute='_compute_assignment_count')
    current_assignment_id = fields.Many2one(
        'fixed.asset.assignment', string='Current Assignment',
        compute='_compute_current_assignment_id', store=True)
    state = fields.Selection(
        selection=[('available', 'In Stock'), ('issued', 'Issued')],
        string='Status', default='available', required=True,
        compute='_compute_state', store=True, tracking=True)
    days_since_issue = fields.Integer(
        string='Days in Use', compute='_compute_days_since_issue')

    @api.depends('assignment_ids.state')
    def _compute_current_assignment_id(self):
        for equipment in self:
            equipment.current_assignment_id = equipment.assignment_ids.filtered(
                lambda assignment: assignment.state == 'issued')[:1]

    @api.depends('assignment_ids')
    def _compute_assignment_count(self):
        for equipment in self:
            equipment.assignment_count = len(equipment.assignment_ids)

    @api.depends('current_assignment_id')
    def _compute_state(self):
        for equipment in self:
            equipment.state = 'issued' if equipment.current_assignment_id else 'available'

    @api.depends('current_assignment_id.days_count')
    def _compute_days_since_issue(self):
        for equipment in self:
            equipment.days_since_issue = equipment.current_assignment_id.days_count

    def action_open_new_assignment(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Issue Asset'),
            'res_model': 'fixed.asset.assignment',
            'view_mode': 'form',
            'context': {'default_equipment_id': self.id},
        }

    def action_return_equipment(self):
        self.ensure_one()
        if not self.current_assignment_id:
            raise UserError(_('%s is not currently issued to anybody.', self.display_name))
        return self.current_assignment_id.action_return()

    def action_view_assignments(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Assignment History'),
            'res_model': 'fixed.asset.assignment',
            'view_mode': 'list,form',
            'domain': [('equipment_id', '=', self.id)],
            'context': {'default_equipment_id': self.id},
        }
