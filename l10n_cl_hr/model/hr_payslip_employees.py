from odoo import models


class HrPayslipEmployees(models.TransientModel):
    _inherit = "hr.payslip.employees"

    def compute_sheet(self):
        run = self.env["hr.payslip.run"].browse(self.env.context.get("active_id")).exists()
        context = dict(self.env.context)
        if run:
            context.update(
                indicadores_id=run.indicadores_id.id,
                movimientos_personal=run.movimientos_personal,
            )
        return super(HrPayslipEmployees, self.with_context(context)).compute_sheet()
