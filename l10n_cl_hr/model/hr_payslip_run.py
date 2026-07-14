from odoo import fields, models
from .hr_payslip import PERSONNEL_MOVEMENTS


class HrPayslipRun(models.Model):
    _inherit = "hr.payslip.run"

    indicadores_id = fields.Many2one("hr.indicadores", string="Indicadores", required=True)
    movimientos_personal = fields.Selection(PERSONNEL_MOVEMENTS, string="Movimientos Personal", default="0")
