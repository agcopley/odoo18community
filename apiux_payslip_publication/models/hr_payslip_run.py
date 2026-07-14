from odoo import api, fields, models


class HrPayslipRun(models.Model):
    _inherit = "hr.payslip.run"

    payslip_visible = fields.Boolean(
        string="Published to Employees",
        compute="_compute_payslip_visible",
        store=False,
    )
    has_published_payslips = fields.Boolean(
        string="Has Published Payslips",
        compute="_compute_payslip_visible",
        store=False,
    )
    payslip_employee_exclude = fields.Boolean(
        string="Exclude Employees Already Processed",
        default=False,
        help=(
            "When payslips are generated, employees already present in another "
            "batch for the same dates and company are excluded."
        ),
    )

    @api.depends("slip_ids", "slip_ids.payslip_visible")
    def _compute_payslip_visible(self):
        for run in self:
            visibility = run.slip_ids.mapped("payslip_visible")
            run.payslip_visible = bool(visibility) and all(visibility)
            run.has_published_payslips = any(visibility)

    def action_publish_payslips(self):
        self.mapped("slip_ids").action_publish_to_employee()
        return True

    def action_unpublish_payslips(self):
        self.mapped("slip_ids").action_unpublish_from_employee()
        return True
