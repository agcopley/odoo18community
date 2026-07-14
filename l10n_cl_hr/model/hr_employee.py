import re

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class HrEmployee(models.Model):
    _inherit = "hr.employee"

    firstname = fields.Char("Nombres")
    last_name = fields.Char("Apellido paterno")
    middle_name = fields.Char("Segundo nombre")
    mothers_name = fields.Char("Apellido materno")
    type_id = fields.Many2one("hr.type.employee", string="Tipo de Empleado")
    formated_vat = fields.Char(string="RUT imprimible", compute="_compute_formated_vat", store=True)

    @api.depends("identification_id")
    def _compute_formated_vat(self):
        for employee in self:
            employee.formated_vat = employee.identification_id or False

    @api.model
    def _get_computed_name(self, last_name, firstname, last_name2=None, middle_name=None):
        return " ".join(filter(None, [firstname, middle_name, last_name, last_name2]))

    @api.onchange("firstname", "mothers_name", "middle_name", "last_name")
    def _onchange_chilean_name(self):
        for employee in self:
            if employee.firstname and employee.last_name:
                employee.name = employee._get_computed_name(
                    employee.last_name, employee.firstname,
                    employee.mothers_name, employee.middle_name,
                )

    @api.onchange("identification_id")
    def _onchange_identification_id_cl(self):
        for employee in self:
            if not employee.identification_id:
                continue
            rut = re.sub(r"[^0-9Kk]", "", employee.identification_id).upper()
            if len(rut) < 2:
                continue
            body, verifier = rut[:-1], rut[-1]
            body = body.zfill(8)
            employee.identification_id = f"{body[:2]}.{body[2:5]}.{body[5:]}-{verifier}"

    @api.model
    def _valid_chilean_rut(self, value):
        rut = re.sub(r"[^0-9Kk]", "", value or "").upper()
        if len(rut) < 2 or not rut[:-1].isdigit():
            return False
        body, verifier = rut[:-1], rut[-1]
        total = sum(int(digit) * factor for digit, factor in zip(reversed(body), [2, 3, 4, 5, 6, 7] * 2))
        expected = 11 - total % 11
        expected = "0" if expected == 11 else "K" if expected == 10 else str(expected)
        return verifier == expected

    @api.constrains("identification_id")
    def _check_identification_id_cl(self):
        for employee in self:
            if not employee.identification_id:
                continue
            if employee.identification_id != "55.555.555-5" and not self._valid_chilean_rut(employee.identification_id):
                raise ValidationError(_("El RUT no tiene un formato o dígito verificador válido."))
            duplicate = self.search_count([
                ("identification_id", "=", employee.identification_id),
                ("id", "!=", employee.id),
            ])
            if employee.identification_id != "55.555.555-5" and duplicate:
                raise ValidationError(_("El RUT debe ser único."))
