from odoo import _, api, fields, models
from odoo.exceptions import UserError


class HrPayslipEmployees(models.TransientModel):
    _inherit = "hr.payslip.employees"

    excluded_employee_ids = fields.Many2many(
        "hr.employee",
        compute="_compute_excluded_employee_ids",
        string="Employees Already Processed",
    )

    def _active_run(self):
        active_id = self.env.context.get("active_id")
        if self.env.context.get("active_model") == "hr.payslip.run" and active_id:
            return self.env["hr.payslip.run"].browse(active_id).exists()
        return self.env["hr.payslip.run"]

    def _duplicate_employees(self, run):
        if not run or not run.payslip_employee_exclude:
            return self.env["hr.employee"]
        other_runs = self.env["hr.payslip.run"].search(
            [
                ("id", "!=", run.id),
                ("date_start", "=", run.date_start),
                ("date_end", "=", run.date_end),
                ("company_id", "=", run.company_id.id),
            ]
        )
        return other_runs.mapped("slip_ids.employee_id")

    @api.depends_context("active_id", "active_model")
    def _compute_excluded_employee_ids(self):
        for wizard in self:
            wizard.excluded_employee_ids = wizard._duplicate_employees(
                wizard._active_run()
            )

    def compute_sheet(self):
        for wizard in self:
            excluded = wizard._duplicate_employees(wizard._active_run())
            if excluded:
                wizard.employee_ids -= excluded
            if not wizard.employee_ids:
                raise UserError(
                    _(
                        "All selected employees are already included in another "
                        "payroll batch for this period."
                    )
                )
        return super().compute_sheet()
