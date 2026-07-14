from datetime import timedelta

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class HrEmployee(models.Model):
    _inherit = "hr.employee"

    workforce_type = fields.Selection(
        [("staff", "Staff"), ("outsourcing", "Outsourcing")],
        string="APIUX Workforce Type",
        default="staff",
        required=True,
        tracking=True,
    )
    is_outsourcing = fields.Boolean(
        string="Outsourcing",
        compute="_compute_is_outsourcing",
        store=True,
    )
    account_executive_id = fields.Many2one(
        "hr.employee",
        string="Account Executive",
        domain="[('id', '!=', id), '|', ('company_id', '=', False), ('company_id', '=', company_id)]",
        tracking=True,
    )
    employee_induction = fields.Boolean(
        string="Induction Completed",
        tracking=True,
    )
    date_employee_induction = fields.Date(
        string="Induction Date",
        tracking=True,
    )
    employee_unlinked = fields.Boolean(
        string="Unlinked",
        default=False,
        tracking=True,
    )
    employee_resigned = fields.Boolean(
        string="Resigned",
        default=False,
        tracking=True,
    )
    afp_months = fields.Integer(
        string="AFP Months",
        default=0,
        help="Legacy informational field for AFP contribution months.",
    )
    has_contract_end_date = fields.Boolean(
        string="Current Contract Has End Date",
        compute="_compute_contract_lifecycle",
    )
    current_contract_end_date = fields.Date(
        string="Current Contract End Date",
        compute="_compute_contract_lifecycle",
    )
    continuous_entry_date = fields.Date(
        string="Continuous Entry Date",
        compute="_compute_contract_lifecycle",
        help="Earliest start date in the employee's latest uninterrupted contract chain.",
    )

    @api.depends("workforce_type")
    def _compute_is_outsourcing(self):
        for employee in self:
            employee.is_outsourcing = employee.workforce_type == "outsourcing"

    @api.onchange("employee_induction")
    def _onchange_employee_induction(self):
        for employee in self:
            if employee.employee_induction and not employee.date_employee_induction:
                employee.date_employee_induction = fields.Date.context_today(employee)
            elif not employee.employee_induction:
                employee.date_employee_induction = False

    @api.constrains("workforce_type", "account_executive_id")
    def _check_outsourcing_account_executive(self):
        for employee in self:
            if employee.workforce_type == "outsourcing" and not employee.account_executive_id:
                raise ValidationError(
                    _("An outsourcing employee must have an account executive.")
                )

    @api.constrains("employee_induction", "date_employee_induction")
    def _check_induction_date(self):
        for employee in self:
            if employee.employee_induction and not employee.date_employee_induction:
                raise ValidationError(
                    _("An induction date is required when induction is completed.")
                )

    @api.depends(
        "contract_ids.date_start",
        "contract_ids.date_end",
        "contract_ids.state",
        "contract_ids.company_id",
        "company_id",
    )
    def _compute_contract_lifecycle(self):
        today = fields.Date.context_today(self)
        for employee in self:
            employee.has_contract_end_date = False
            employee.current_contract_end_date = False
            employee.continuous_entry_date = False

            contracts = employee.contract_ids.filtered(
                lambda contract: contract.state != "cancel"
                and contract.company_id == employee.company_id
            ).sorted(lambda contract: (contract.date_start, contract.id))
            if not contracts:
                continue

            active = contracts.filtered(
                lambda contract: contract.date_start <= today
                and (not contract.date_end or contract.date_end >= today)
            )
            started = contracts.filtered(lambda contract: contract.date_start <= today)
            if active:
                current = active[-1]
            elif started:
                current = started[-1]
            else:
                current = contracts[0]

            employee.current_contract_end_date = current.date_end
            employee.has_contract_end_date = bool(current.date_end)

            chain_start = current.date_start
            cursor_start = current.date_start
            prior_contracts = contracts.filtered(
                lambda contract: contract.id != current.id
                and contract.date_start < cursor_start
            ).sorted(lambda contract: (contract.date_start, contract.id), reverse=True)
            for prior in prior_contracts:
                if not prior.date_end or prior.date_end >= cursor_start - timedelta(days=1):
                    chain_start = min(chain_start, prior.date_start)
                    cursor_start = prior.date_start
                else:
                    break
            employee.continuous_entry_date = chain_start

    def _check_hr_user(self):
        if not self.env.user.has_group("hr.group_hr_user"):
            raise ValidationError(_("Only HR users may change workforce status."))

    def action_mark_unlinked(self):
        self._check_hr_user()
        self.write({"employee_unlinked": True})
        return True

    def action_mark_linked(self):
        self._check_hr_user()
        self.write({"employee_unlinked": False})
        return True

    def action_mark_resigned(self):
        self._check_hr_user()
        self.write({"employee_resigned": True})
        return True

    def action_clear_resigned(self):
        if not self.env.user.has_group("hr.group_hr_manager"):
            raise ValidationError(_("Only an HR manager may clear resigned status."))
        self.write({"employee_resigned": False})
        return True
