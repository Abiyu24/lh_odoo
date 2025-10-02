from odoo import models, fields, api
from odoo.exceptions import UserError
from datetime import date


class PurchaseRFQVendorEvaluationLine(models.Model):
    _name = 'purchase.rfq.vendor.evaluation.line'
    _description = 'Vendor Evaluation Line for Products'

    evaluation_id = fields.Many2one('purchase.rfq.vendor.evaluation', string="Vendor Evaluation", required=True)
    product_id = fields.Many2one('product.product', string="Product", required=True)
    price_unit = fields.Float(string="Unit Price", required=True)
    # Add other fields as needed for criteria, e.g., delivery time per product


class ResPartner(models.Model):
    _inherit = 'res.partner'

    reorder_capacity = fields.Float(string="Capacity to Supply Reorder", default=0.05)
    ease_of_transportation = fields.Float(string="Ease of Transportation ", default=0.05)
    customer_care = fields.Float(string="Customer Care (Weight)", default=0.05)
    location = fields.Float(string="Location (Weight)", default=0.1)
    packing_quality = fields.Float(string="Quality of Packing (Weight)",
                                   default=0.05)


class PurchaseRFQVendorEvaluationCriteria(models.Model):
    _name = 'purchase.rfq.vendor.evaluation.criteria'
    _description = 'Vendor Evaluation Criteria for RFQ'

    purchase_id = fields.Many2one('local.create.rfq', string="RFQ", required=True)
    delivery_time_weight = fields.Float(string="Delivery Time (Weight%)", default=20.0)
    product_cost_weight = fields.Float(string="Product Cost (Weight)", default=25.0)
    credit_term_weight = fields.Float(string="Credit Term (Weight)", default=5.0)
    location_weight = fields.Float(string="Location (Weight)", default=10.0)
    transport_cost_weight = fields.Float(string="Transport Cost (Weight)", default=10.0)
    packing_quality_weight = fields.Float(string="Quality of Packing (Weight)", default=5.0)
    customer_care_weight = fields.Float(string="Customer Care (Weight)", default=5.0)
    ease_of_transportation_weight = fields.Float(string="Ease of Transportation (Weight)", default=10.0)
    reorder_capacity_weight = fields.Float(string="Capacity to Supply Reorder (Weight)", default=10.0)

    _sql_constraints = [
        ('unique_purchase_id', 'unique(purchase_id)', 'The evaluation criteria for this RFQ already exists.')
    ]

    @api.model
    def create(self, vals):
        # Create the record first to apply the SQL constraint for uniqueness
        record = super(PurchaseRFQVendorEvaluationCriteria, self).create(vals)

        # Calculate and validate weight total
        record.calculate_weight_total()

        return record

    def write(self, vals):
        # Call the original write method
        result = super(PurchaseRFQVendorEvaluationCriteria, self).write(vals)

        # Calculate and validate weight total after updating
        self.calculate_weight_total()

        return result

    @api.depends('product_line_ids', 'delivery_time', 'product_cost', 'credit_term', 'location',
                 'transport_cost', 'packing_quality', 'customer_care', 'ease_of_transportation', 'reorder_capacity')
    def calculate_weight_total(self):
        for record in self:
            weight_total = (record.delivery_time_weight + record.product_cost_weight + record.credit_term_weight +
                            record.location_weight + record.transport_cost_weight + record.packing_quality_weight +
                            record.customer_care_weight + record.ease_of_transportation_weight +
                            record.reorder_capacity_weight)
            if weight_total != 100:
                raise UserError("The total value of the weights should be exactly 100%.")


class PurchaseRFQVendorEvaluation(models.Model):
    _name = 'purchase.rfq.vendor.evaluation'
    _description = 'Vendor Evaluation for RFQ'

    purchase_id = fields.Many2one('local.create.rfq', string="RFQ", required=True)
    vendor_id = fields.Many2one('res.partner', string="Vendor", required=True)
    product_line_ids = fields.One2many('purchase.rfq.vendor.evaluation.line', 'evaluation_id', string="Product Lines")

    # Criteria fields with weighting
    delivery_date = fields.Date(string="Delivery Time")
    delivery_time = fields.Float(string="Delivery Time (Weight)", compute="_get_delivery_time_score", default=0.2)
    product_cost = fields.Float(string="Product Cost (%)", compute="_get_product_cost_score")
    credit_term = fields.Float(string="Credit Term (Days)", default=0.1)
    credit_term_average = fields.Float(string="Credit Term (%)", compute="_get_credit_term_score")
    location = fields.Float(related="vendor_id.location", string="Location (km)")
    transport_cost_average = fields.Float("Transport Cost (%)", compute="_get_transport_cost_score")
    location_average = fields.Float(string="Location Average (%)", compute="_get_transport_location_score")
    transport_cost = fields.Float(string="Transport Cost", default=1.0)
    ease_of_transportation_average = fields.Float(string="Ease of Transportation (%)",
                                                  compute="_get_ease_of_transportation_score")
    packing_quality = fields.Float(related="vendor_id.packing_quality", string="Quality of Packing (in %)")
    packing_quality_average = fields.Float(string="Quality of Packing (%)", compute="_get_packing_quality_score")
    customer_care = fields.Float(related='vendor_id.customer_care', string="Customer Care (in %)")
    customer_care_average = fields.Float(string="Customer Care (%)", compute="_get_customer_care_score")
    ease_of_transportation = fields.Float(related="vendor_id.ease_of_transportation",
                                          string="Ease of Transportation (%)")
    reorder_capacity = fields.Float(related="vendor_id.reorder_capacity", string="Capacity to Supply Reorder (%)")
    reorder_capacity_average = fields.Float(string="Reorder Capacity (%)", compute="_get_reorder_capacity_score")

    # Computed fields for weights
    delivery_time_weight = fields.Float(
        string="Delivery Time Weight",
        compute="_compute_delivery_time_weight",
        store=False
    )
    product_cost_weight = fields.Float(
        string="Product Cost Weight",
        compute="_compute_product_cost_weight",
        store=False
    )
    credit_term_weight = fields.Float(
        string="Credit Term Weight",
        compute="_compute_credit_term_weight",
        store=False
    )
    location_weight = fields.Float(
        string="Location Weight",
        compute="_compute_location_weight",
        store=False
    )
    transport_cost_weight = fields.Float(
        string="Transport Cost Weight",
        compute="_compute_transport_cost_weight",
        store=False
    )
    packing_quality_weight = fields.Float(
        string="Packing Quality Weight",
        compute="_compute_packing_quality_weight",
        store=False
    )
    customer_care_weight = fields.Float(
        string="Customer Care Weight",
        compute="_compute_customer_care_weight",
        store=False
    )
    ease_of_transportation_weight = fields.Float(
        string="Ease of Transportation Weight",
        compute="_compute_ease_of_transportation_weight",
        store=False
    )
    reorder_capacity_weight = fields.Float(
        string="Reorder Capacity Weight",
        compute="_compute_reorder_capacity_weight",
        store=False
    )

    @api.onchange('purchase_id')
    def _onchange_purchase_id(self):
        """ Populate product lines based on the selected purchase order. """
        if self.purchase_id:
            # Clear existing product lines
            self.product_line_ids = [(5, 0, 0)]
            # Fetch the products from the purchase order
            for line in self.purchase_id.order_line:
                self.product_line_ids = [(0, 0, {
                    'product_id': line.product_id.id,
                    'price_unit': line.price_unit,
                })]

    @api.depends('purchase_id')
    def _compute_delivery_time_weight(self):
        for record in self:
            record.delivery_time_weight = record.purchase_id.purchase_valuation_criteria_ids.delivery_time_weight if record.purchase_id else 0.0

    @api.depends('purchase_id')
    def _compute_product_cost_weight(self):
        for record in self:
            record.product_cost_weight = record.purchase_id.purchase_valuation_criteria_ids.product_cost_weight if record.purchase_id else 0.0

    @api.depends('purchase_id')
    def _compute_credit_term_weight(self):
        for record in self:
            record.credit_term_weight = record.purchase_id.purchase_valuation_criteria_ids.credit_term_weight if record.purchase_id else 0.0

    @api.depends('purchase_id')
    def _compute_location_weight(self):
        for record in self:
            record.location_weight = record.purchase_id.purchase_valuation_criteria_ids.location_weight if record.purchase_id else 0.0

    @api.depends('purchase_id')
    def _compute_transport_cost_weight(self):
        for record in self:
            record.transport_cost_weight = record.purchase_id.purchase_valuation_criteria_ids.transport_cost_weight if record.purchase_id else 0.0

    @api.depends('purchase_id')
    def _compute_packing_quality_weight(self):
        for record in self:
            record.packing_quality_weight = record.purchase_id.purchase_valuation_criteria_ids.packing_quality_weight if record.purchase_id else 0.0

    @api.depends('purchase_id')
    def _compute_customer_care_weight(self):
        for record in self:
            record.customer_care_weight = record.purchase_id.purchase_valuation_criteria_ids.customer_care_weight if record.purchase_id else 0.0

    @api.depends('purchase_id')
    def _compute_ease_of_transportation_weight(self):
        for record in self:
            record.ease_of_transportation_weight = record.purchase_id.purchase_valuation_criteria_ids.ease_of_transportation_weight if record.purchase_id else 0.0

    @api.depends('purchase_id')
    def _compute_reorder_capacity_weight(self):
        for record in self:
            record.reorder_capacity_weight = record.purchase_id.purchase_valuation_criteria_ids.reorder_capacity_weight if record.purchase_id else 0.0

    total_score = fields.Float(string="Total Score", compute="_compute_total_score")
    winning_vendor = fields.Boolean(string="Winning Vendor", default=False)

    @api.onchange('vendor_id')
    def _onchange_purchase_id(self):
        """ Populate product lines based on the selected purchase order. """
        if self.purchase_id:
            # Clear existing product lines
            self.product_line_ids = [(5, 0, 0)]
            # Fetch the products from the purchase order
            for line in self.purchase_id.order_line:
                self.product_line_ids = [(0, 0, {
                    'product_id': line.product_id.id,
                    'price_unit': line.price_unit,
                })]

    def _get_ease_of_transportation_score(self):
        """Calculates the ease of transportation score based on how each vendor's ease of transportation compares to the lowest ease of transportation across all vendors for the same purchase order."""
        for record in self:
            all_evaluations = self.search([('purchase_id', '=', record.purchase_id.id)])
            min_ease_of_transportation = min(
                (eval.ease_of_transportation for eval in all_evaluations if eval.ease_of_transportation is not None),
                default=0.0
            )

            if min_ease_of_transportation == 0.0:
                record.ease_of_transportation_average = (
                                                                    10 * record.purchase_id.purchase_valuation_criteria_ids.ease_of_transportation_weight) / 100  # Default score if no data
                continue

            # Calculate the score (lower values get higher scores)
            if record.ease_of_transportation <= min_ease_of_transportation:
                line_score = 100  # Full score for the lowest or equal ease of transportation
            else:
                ease_diff = record.ease_of_transportation - min_ease_of_transportation
                line_score = max(0, 100 - ((ease_diff / min_ease_of_transportation) * 100))

            record.ease_of_transportation_average = (
                                                                line_score * record.purchase_id.purchase_valuation_criteria_ids.ease_of_transportation_weight) / 100

    def _get_packing_quality_score(self):
        """Calculates the packing quality score based on how each vendor's packing quality compares to the highest packing quality across all vendors for the same purchase order."""
        for record in self:
            all_evaluations = self.search([('purchase_id', '=', record.purchase_id.id)])
            max_packing_quality = max(
                (eval.packing_quality for eval in all_evaluations if eval.packing_quality is not None),
                default=0.0
            )

            if max_packing_quality == 0.0:
                record.packing_quality_average = (
                                                             10 * record.purchase_id.purchase_valuation_criteria_ids.packing_quality_weight) / 100  # Default score if no packing quality is found
                continue

            line_score = 0
            if record.packing_quality >= max_packing_quality:
                line_score = 100  # Full score for the highest or equal packing quality
            else:
                quality_diff = max_packing_quality - record.packing_quality
                line_score = max(0, 100 - ((quality_diff / max_packing_quality) * 100))

            record.packing_quality_average = (
                                                         line_score * record.purchase_id.purchase_valuation_criteria_ids.packing_quality_weight) / 100

    def _get_customer_care_score(self):
        """Calculates the customer care score based on how each vendor's customer care compares to the highest customer care across all vendors for the same purchase order."""
        for record in self:
            all_evaluations = self.search([('purchase_id', '=', record.purchase_id.id)])
            max_customer_care = max(
                (eval.customer_care for eval in all_evaluations if eval.customer_care is not None),
                default=0.0
            )

            if max_customer_care == 0.0:
                record.customer_care_average = (
                                                           10 * record.purchase_id.purchase_valuation_criteria_ids.customer_care_weight) / 100  # Default score if no customer care is found
                continue

            line_score = 0
            if record.customer_care >= max_customer_care:
                line_score = 100  # Full score for the highest or equal customer care
            else:
                care_diff = max_customer_care - record.customer_care
                line_score = max(0, 100 - ((care_diff / max_customer_care) * 100))

            record.customer_care_average = (
                                                       line_score * record.purchase_id.purchase_valuation_criteria_ids.customer_care_weight) / 100

    def _get_reorder_capacity_score(self):
        """Calculates the reorder capacity score based on how each vendor's reorder capacity compares to the highest reorder capacity across all vendors for the same purchase order."""
        for record in self:
            all_evaluations = self.search([('purchase_id', '=', record.purchase_id.id)])
            max_reorder_capacity = max(
                (eval.reorder_capacity for eval in all_evaluations if eval.reorder_capacity is not None),
                default=0.0
            )

            if max_reorder_capacity == 0.0:
                record.reorder_capacity_average = (
                                                              10 * record.purchase_id.purchase_valuation_criteria_ids.reorder_capacity_weight) / 100  # Default score if no reorder capacity is found
                continue

            line_score = 0
            if record.reorder_capacity >= max_reorder_capacity:
                line_score = 100  # Full score for the highest or equal reorder capacity
            else:
                capacity_diff = max_reorder_capacity - record.reorder_capacity
                line_score = max(0, 100 - ((capacity_diff / max_reorder_capacity) * 100))

            record.reorder_capacity_average = (
                                                          line_score * record.purchase_id.purchase_valuation_criteria_ids.reorder_capacity_weight) / 100

    def _get_transport_cost_score(self):
        """
        Calculates the transport cost score based on how each vendor's transport cost compares to the lowest transport
        cost across all vendors for the same purchase order.
        """
        for record in self:
            # Fetch all evaluations for the same purchase order
            all_evaluations = self.search([('purchase_id', '=', record.purchase_id.id)])

            # Initialize the minimum transport cost
            min_transport_cost = min(
                (eval.transport_cost for eval in all_evaluations if eval.transport_cost is not None),
                default=0.0
            )

            if min_transport_cost == 0.0:
                # If there's no valid transport cost, set a default score
                record.transport_cost_average = (
                                                            10 * record.purchase_id.purchase_valuation_criteria_ids.transport_cost_weight) / 100  # Default score if no transport cost is found
                continue

            # Calculate the score for this vendor based on their transport cost
            if record.transport_cost <= min_transport_cost:
                line_score = 100  # Full score for the lowest or equal transport cost
            else:
                # Proportional score for higher transport costs
                transport_cost_diff = record.transport_cost - min_transport_cost
                line_score = max(0, 100 - ((transport_cost_diff / min_transport_cost) * 100))
                print("Vendor ID: %s | Transport Cost: %s | Min Transport Cost: %s | Transport Cost Score: %s",
                      record.vendor_id.id, record.transport_cost, min_transport_cost, line_score)

            # Apply the score to the transport cost field
            record.transport_cost_average = (
                                                        line_score * record.purchase_id.purchase_valuation_criteria_ids.transport_cost_weight) / 100
            print("Transport Cost Score for Vendor %s: %s", record.vendor_id.id, record.transport_cost)

    def _get_transport_location_score(self):
        """
        Calculates the location cost score based on how each vendor's transport cost compares to the lowest transport
        cost across all vendors for the same purchase order.
        """
        for record in self:
            # Fetch all evaluations for the same purchase order
            all_evaluations = self.search([('purchase_id', '=', record.purchase_id.id)])

            # Initialize the minimum transport cost
            min_transport_cost = min(
                (eval.location for eval in all_evaluations if eval.location is not None),
                default=0.0
            )

            if min_transport_cost == 0.0:
                # If there's no valid transport cost, set a default score
                record.location_average = (
                                                      10 * record.purchase_id.purchase_valuation_criteria_ids.location_weight) / 100  # Default score if no transport cost is found
                continue

            # Calculate the score for this vendor based on their transport cost
            if record.location <= min_transport_cost:
                line_score = 100  # Full score for the lowest or equal transport cost
            else:
                # Proportional score for higher transport costs
                transport_cost_diff = record.location - min_transport_cost
                line_score = max(0, 100 - ((transport_cost_diff / min_transport_cost) * 100))

            # Apply the score to the transport cost field
            record.location_average = (
                                                  line_score * record.purchase_id.purchase_valuation_criteria_ids.location_weight) / 100
            print("Transport Cost Score for Vendor %s: %s", record.vendor_id.id, record.transport_cost)

    def _get_credit_term_score(self):
        """
        Calculates the credit term score based on how each vendor's credit term compares to the highest credit
        term across all vendors for the same purchase order.
        """
        for record in self:
            # Fetch all evaluations for the same purchase order
            all_evaluations = self.search([('purchase_id', '=', record.purchase_id.id)])

            # Initialize the maximum credit term
            max_credit_term = max(
                (eval.credit_term for eval in all_evaluations if eval.credit_term is not None),
                default=0.0
            )

            if max_credit_term == 0.0:
                # If there's no valid credit term, set a default score
                record.credit_term_average = (
                                                         10 * record.purchase_id.purchase_valuation_criteria_ids.credit_term_weight) / 100  # Default score if no credit term is found
                continue

            # Calculate the score for this vendor based on their credit term
            if record.credit_term >= max_credit_term:
                line_score = 100  # Full score for the highest or equal credit term
            else:
                # Proportional score for lower credit terms
                credit_term_diff = max_credit_term - record.credit_term
                line_score = max(0, 100 - ((credit_term_diff / max_credit_term) * 100))

            # Apply the score to the credit term field
            record.credit_term_average = (
                                                     line_score * record.purchase_id.purchase_valuation_criteria_ids.credit_term_weight) / 100
            print("Credit Term Score for Vendor %s: %s", record.vendor_id.id, record.credit_term_average)

    def _get_delivery_time_score(self):
        """Calculates delivery time score based on recency compared to the earliest delivery date among evaluations."""
        for record in self:
            # Fetch all evaluations for the same purchase order with a valid delivery date
            evaluations = self.search([
                ('purchase_id', '=', record.purchase_id.id),
                ('delivery_date', '!=', False)
            ])

            if not evaluations or not isinstance(record.delivery_date, date):
                # If no valid evaluations or delivery_date is missing, set a default score
                record.delivery_time = 0.0
                continue

            # Get a list of valid dates for calculations
            delivery_dates = [eval.delivery_date for eval in evaluations if isinstance(eval.delivery_date, date)]
            if not delivery_dates:
                record.delivery_time = 0.0
                continue

            min_delivery_date = min(delivery_dates)
            if record.delivery_date == min_delivery_date:
                record.delivery_time = (
                                                   100.0 * record.purchase_id.purchase_valuation_criteria_ids.delivery_time_weight) / 100  # Full score for the earliest delivery date
                continue

            # Calculate proportional score based on closeness to the earliest delivery date
            delivery_diff_days = (record.delivery_date - min_delivery_date).days
            max_diff_days = max((eval.delivery_date - min_delivery_date).days for eval in evaluations if
                                eval.delivery_date > min_delivery_date)

            record.delivery_time = 100 - (delivery_diff_days / max_diff_days * 100) if max_diff_days else 0

            record.delivery_time = (
                                               record.delivery_time * record.purchase_id.purchase_valuation_criteria_ids.delivery_time_weight) / 100

    @api.depends('product_line_ids', 'delivery_time', 'product_cost', 'credit_term', 'location',
                 'transport_cost', 'packing_quality', 'customer_care', 'ease_of_transportation', 'reorder_capacity')
    def _compute_total_score(self):
        for evaluation in self:
            for record in self:
                total_score = 0
                # Calculate each criterion's weighted score
                total_score += record.delivery_time
                total_score += record.product_cost
                total_score += record.credit_term_average
                total_score += record.packing_quality_average
                total_score += record.location_average
                total_score += record.reorder_capacity_average
                total_score += record.ease_of_transportation_average
                total_score += record.customer_care_average
                total_score += record.transport_cost_average
                record.total_score = total_score

    def _get_product_cost_score(self):
        """
        Calculates the product cost score based on how each vendor's product line prices compare to the lowest price
        across all vendors for each product.
        """
        for record in self:  # Loop through each record individually
            # Get all product lines for the current RFQ (purchase order)
            all_product_lines = self.env['purchase.rfq.vendor.evaluation.line'].search([
                ('evaluation_id.purchase_id', '=', record.purchase_id.id)
            ])

            # Initialize a dictionary to store the minimum price for each product across all vendors
            min_prices = {}
            for line in all_product_lines:
                # For each product, find the lowest price across all vendor lines
                if line.product_id not in min_prices or line.price_unit < min_prices[line.product_id]:
                    min_prices[line.product_id] = line.price_unit

            # If no minimum prices were found, set a default score
            if not min_prices:
                record.product_cost = 10  # Default score if no prices are found
                continue

            # Calculate score for this vendor based on their product line prices
            total_product_cost_score = 0
            valid_lines_count = 0  # Count of valid lines for averaging

            for line in record.product_line_ids:
                min_price = min_prices.get(line.product_id)
                if min_price:
                    # Calculate the score for this product line relative to the minimum price
                    if line.price_unit <= min_price:
                        line_score = 100  # Full score for the lowest or equal price
                    else:
                        # Proportional score for higher prices
                        price_difference = line.price_unit - min_price
                        line_score = max(0, 100 - ((price_difference / min_price) * 100))
                        print("Product ID: %s | Vendor Price: %s | Min Price: %s | Line Score: %s",
                              line.product_id.id, line.price_unit, min_price, line_score)

                    total_product_cost_score += line_score
                    valid_lines_count += 1  # Increment valid lines count
                else:
                    # If no minimum price is found, skip this line
                    continue

            # Calculate the average score across all valid product lines
            print("total score and valid count", total_product_cost_score, valid_lines_count)
            if valid_lines_count > 0:
                average_score = (total_product_cost_score / valid_lines_count)
            else:
                average_score = 0  # No valid lines to calculate score

            print("average acore", average_score)

            # Apply the weight if needed (make sure this is the intended behavior)
            record.product_cost = (
                                              average_score * record.purchase_id.purchase_valuation_criteria_ids.product_cost_weight) / 100
            print('product score for each', record.product_cost)

    def calculate_best_vendor(self):
        """Calculates the best vendor based on the highest total score."""
        # Fetch all evaluations for the current purchase order
        evaluations = self.search([('purchase_id', '=', self.purchase_id.id)])

        if not evaluations:
            return  # No evaluations found, exit the method

        # Find the evaluation with the highest total score
        best_evaluation = max(evaluations, key=lambda eval: eval.total_score)

        # Mark this evaluation as the winning vendor
        for evaluation in evaluations:
            evaluation.winning_vendor = False  # Reset any previous winners
        best_evaluation.winning_vendor = True  # Set the current best evaluation as the winner

        # Update the purchase order with the winning vendor's ID
        self.purchase_id.partner_id = best_evaluation.vendor_id.id
        self.purchase_id.date_planned = best_evaluation.delivery_date

        # Update order lines with the winning vendor's product line prices
        for line in self.purchase_id.order_line:
            line.price_unit = next(
                (pl.price_unit for pl in best_evaluation.product_line_ids if pl.product_id == line.product_id),
                line.price_unit)  # Keep current price if no match found


