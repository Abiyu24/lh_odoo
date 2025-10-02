from odoo import models, fields, api, _
from odoo.exceptions import UserError

class StockPicking(models.Model):
    _inherit = 'stock.picking'

    approval_state = fields.Selection([
        ('draft', 'Draft'),
        ('waiting_approval', 'Waiting Approval'),
        ('approved', 'Approved'),
        ('done', 'Done')
    ], string='Approval State', default='draft', tracking=True)

    def action_submit_for_approval(self):
        for picking in self:
            if picking.picking_type_code != 'incoming':
                raise UserError("Approval is only required for incoming receipts.")
            picking.approval_state = 'waiting_approval'

    def action_approve_receipt(self):
        for picking in self:
            if picking.approval_state != 'draft':
                raise UserError("Only requests in 'Waiting Approval' can be approved.")
            picking.approval_state = 'approved'
            # Optional: Validate picking automatically
            picking.button_validate()