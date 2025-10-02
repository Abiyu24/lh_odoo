from odoo import models, fields

class PurchaseComparisonSheet(models.Model):
    _name = 'purchase.comparison.sheet'
    _description = 'Purchase Comparison Sheet'

    name = fields.Char(required=True, default=lambda self: self.env['ir.sequence'].next_by_code('purchase.comparison.sheet'))
    purchase_order_ids = fields.One2many('local.create.rfq', 'comparison_sheet_id', string="RFQs")
    line_ids = fields.One2many('purchase.comparison.line', 'comparison_id', string="Comparison Lines")
    state = fields.Selection([
        ('draft', 'Draft'),
        ('review', 'Under Review'),
        ('approved', 'Approved'),
    ], default='draft', string="Status")

class PurchaseComparisonLine(models.Model):
    _name = 'purchase.comparison.line'
    _description = 'Purchase Comparison Line'

    comparison_id = fields.Many2one('purchase.comparison.sheet', string="Comparison Sheet")
    supplier_id = fields.Many2one('res.partner', string="Supplier")
    product_id = fields.Many2one('product.product', string="Product")
    unit_price = fields.Float(string="Unit Price")
    total_price = fields.Float(string="Total Price")
    payment_terms = fields.Char(string="Payment Terms")
    delivery_time = fields.Char(string="Delivery Time")
