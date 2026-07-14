import re
import secrets
import string

from odoo import _, fields, models
from odoo.exceptions import UserError


class HrEmployee(models.Model):
    _inherit = "hr.employee"

    payslip_password = fields.Char(
        string="Payslip PDF Password",
        groups="hr.group_hr_manager",
        copy=False,
        help=(
            "Password used to encrypt the employee's protected payslip PDF. "
            "When possible it is derived from the Chilean RUT without punctuation "
            "or verification digit; otherwise a random password is generated."
        ),
    )

    def _get_default_payslip_password(self):
        self.ensure_one()
        rut = re.sub(r"[^0-9Kk]", "", self.identification_id or "").upper()
        if len(rut) >= 2 and rut[:-1].isdigit():
            return rut[:-1]
        alphabet = string.ascii_letters + string.digits
        return "".join(secrets.choice(alphabet) for _index in range(12))

    def _ensure_payslip_password(self):
        for employee in self.sudo():
            if not employee.payslip_password:
                employee.payslip_password = employee._get_default_payslip_password()
        return True

    def action_generate_payslip_password(self):
        if not self.env.user.has_group("hr.group_hr_manager"):
            raise UserError(_("Only an HR manager may generate payslip passwords."))
        for employee in self:
            employee.payslip_password = employee._get_default_payslip_password()
        return True
