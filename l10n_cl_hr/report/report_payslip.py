from odoo import models


class PayslipReport(models.AbstractModel):
    _inherit = "report.payroll.report_payslipdetails"
