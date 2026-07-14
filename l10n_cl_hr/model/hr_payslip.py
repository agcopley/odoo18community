from odoo import api, fields, models, _


PERSONNEL_MOVEMENTS = [
    ("0", "Sin Movimiento en el Mes"),
    ("1", "Contratación a plazo indefinido"),
    ("2", "Retiro"),
    ("3", "Subsidios (Licencias Médicas)"),
    ("4", "Permiso Sin Goce de Sueldos"),
    ("5", "Incorporación en el Lugar de Trabajo"),
    ("6", "Accidentes del Trabajo"),
    ("7", "Contratación a plazo fijo"),
    ("8", "Cambio Contrato plazo fijo a plazo indefinido"),
    ("11", "Otros Movimientos (Ausentismos)"),
    ("12", "Reliquidación, Premio, Bono"),
]


class HrPayslip(models.Model):
    _inherit = "hr.payslip"

    indicadores_id = fields.Many2one(
        "hr.indicadores", string="Indicadores", required=True,
        help="Indicadores previsionales aplicables al período",
    )
    movimientos_personal = fields.Selection(PERSONNEL_MOVEMENTS, string="Código Movimiento", default="0")
    date_start_mp = fields.Date("Fecha Inicio MP")
    date_end_mp = fields.Date("Fecha Fin MP")

    @api.model_create_multi
    def create(self, vals_list):
        context = self.env.context
        for vals in vals_list:
            if context.get("indicadores_id") and not vals.get("indicadores_id"):
                vals["indicadores_id"] = context["indicadores_id"]
            if context.get("movimientos_personal") and not vals.get("movimientos_personal"):
                vals["movimientos_personal"] = context["movimientos_personal"]
        return super().create(vals_list)

    def get_worked_day_lines(self, contracts, date_from, date_to):
        lines = super().get_worked_day_lines(contracts, date_from, date_to)
        attendance = next((line for line in lines if line.get("code") == "WORK100"), None)
        if not attendance:
            return lines
        leave_lines = [line for line in lines if line.get("code") != "WORK100"]
        leave_days = sum(line.get("number_of_days") or 0.0 for line in leave_lines)
        effective = attendance.copy()
        effective.update({"name": _("Días de trabajo efectivos"), "sequence": 2, "code": "EFF100"})
        actual_days = effective.get("number_of_days") or 0.0
        attendance["number_of_days"] = actual_days if actual_days < 5 else max(30 - leave_days, 0)
        return [attendance, effective, *leave_lines]
