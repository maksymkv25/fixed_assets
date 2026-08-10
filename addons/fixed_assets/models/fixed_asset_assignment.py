from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class FixedAssetAssignment(models.Model):
    _name = 'fixed.asset.assignment'
    _description = 'Fixed Asset Assignment'
    _inherit = ['mail.thread']
    _order = 'date_issued desc, id desc'

    name = fields.Char(
        string='Reference', required=True, copy=False, readonly=True,
        default=lambda self: _('New'))
    equipment_id = fields.Many2one(
        'maintenance.equipment', string='Equipment', required=True,
        ondelete='cascade', tracking=True)
    employee_id = fields.Many2one(
        'hr.employee', string='Employee', required=True,
        ondelete='restrict', tracking=True)
    date_issued = fields.Date(
        string='Issue Date', required=True, tracking=True,
        default=fields.Date.context_today)
    date_returned = fields.Date(string='Return Date', copy=False, tracking=True)
    days_count = fields.Integer(string='Days in Use', compute='_compute_days_count')
    state = fields.Selection(
        selection=[('draft', 'Draft'), ('issued', 'Issued'), ('returned', 'Returned')],
        string='Status', default='draft', required=True, copy=False, tracking=True)

    @api.constrains('date_issued')
    def _check_date_issued_not_in_the_past(self):
        today = fields.Date.context_today(self)
        for assignment in self:
            if assignment.date_issued < today:
                raise ValidationError(_('The issue date cannot be in the past.'))

    @api.constrains('date_issued', 'date_returned')
    def _check_return_after_issue(self):
        for assignment in self:
            if assignment.date_returned and assignment.date_returned < assignment.date_issued:
                raise ValidationError(_('The return date cannot be earlier than the issue date.'))

    @api.depends('date_issued', 'date_returned', 'state')
    def _compute_days_count(self):
        today = fields.Date.context_today(self)
        for assignment in self:
            if assignment.state == 'draft':
                assignment.days_count = 0
            else:
                end_date = assignment.date_returned or today
                assignment.days_count = (end_date - assignment.date_issued).days

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'fixed.asset.assignment') or _('New')
        return super().create(vals_list)

    def action_issue(self):
        for assignment in self:
            if assignment.state != 'draft':
                raise UserError(_('Only a draft assignment can be issued.'))
            held_by = assignment.equipment_id.current_assignment_id
            if held_by:
                raise UserError(_(
                    '%(equipment)s is currently issued to %(employee)s.',
                    equipment=assignment.equipment_id.display_name,
                    employee=held_by.employee_id.display_name))
            assignment.state = 'issued'
            equipment = assignment.equipment_id
            if equipment.equipment_assign_to != 'employee':
                equipment.equipment_assign_to = 'employee'
                equipment.flush_recordset()
            equipment.write({
                'employee_id': assignment.employee_id.id,
                'assign_date': assignment.date_issued,
            })
        return True

    def action_return(self):
        for assignment in self:
            if assignment.state != 'issued':
                raise UserError(_('Only an issued assignment can be returned.'))
            assignment.write({
                'state': 'returned',
                'date_returned': assignment.date_returned or fields.Date.context_today(assignment),
            })
            assignment.equipment_id.write({'employee_id': False, 'assign_date': False})
        return True
