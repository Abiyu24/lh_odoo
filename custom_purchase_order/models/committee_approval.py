from odoo import models, fields

class PurchaseCommitteeApproval(models.Model):
    _name = 'purchase.committee.approval'
    _description = 'Committee Member Approval'

    purchase_order_id = fields.Many2one('local.create.rfq', string="Purchase Order")
    user_id = fields.Many2one('res.users', string="Reviewer", required=True)
    approved = fields.Boolean(string="Approved")
    note = fields.Text(string="Comments")
