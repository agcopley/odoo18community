import logging
from datetime import timedelta

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError

_logger = logging.getLogger(__name__)


class HrContractAnnex(models.Model):
    _name = "hr.contract.annex"
    _description = "Contract Annex"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "effective_date desc, id desc"

    name = fields.Char(
        string="Reference",
        default="New",
        required=True,
        copy=False,
        readonly=True,
        tracking=True,
    )
    contract_id = fields.Many2one(
        "hr.contract",
        string="Contract",
        required=True,
        ondelete="restrict",
        tracking=True,
        index=True,
    )
    employee_id = fields.Many2one(
        "hr.employee",
        related="contract_id.employee_id",
        string="Employee",
        store=True,
        readonly=True,
        index=True,
    )
    company_id = fields.Many2one(
        "res.company",
        related="contract_id.company_id",
        store=True,
        readonly=True,
        index=True,
    )
    currency_id = fields.Many2one(
        "res.currency",
        related="company_id.currency_id",
        readonly=True,
    )
    effective_date = fields.Date(required=True, tracking=True, index=True)
    motive = fields.Char(string="Reason", required=True, tracking=True)
    notes = fields.Html()
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("scheduled", "Scheduled"),
            ("applied", "Applied"),
            ("cancelled", "Cancelled"),
        ],
        default="draft",
        required=True,
        tracking=True,
        copy=False,
        index=True,
    )
    applied_on = fields.Datetime(readonly=True, copy=False, tracking=True)

    change_wage = fields.Boolean(string="Change Wage")
    old_wage = fields.Monetary(readonly=True, currency_field="currency_id")
    new_wage = fields.Monetary(currency_field="currency_id")

    change_job = fields.Boolean(string="Change Job Position")
    old_job_id = fields.Many2one("hr.job", readonly=True)
    new_job_id = fields.Many2one(
        "hr.job",
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )

    change_schedule = fields.Boolean(string="Change Working Schedule")
    old_resource_calendar_id = fields.Many2one("resource.calendar", readonly=True)
    new_resource_calendar_id = fields.Many2one(
        "resource.calendar",
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )

    change_contract_type = fields.Boolean(string="Change Contract Type")
    old_contract_type_id = fields.Many2one("hr.contract.type", readonly=True)
    new_contract_type_id = fields.Many2one("hr.contract.type")

    change_end_date = fields.Boolean(string="Change Contract End Date")
    old_end_date = fields.Date(readonly=True)
    make_indefinite = fields.Boolean(
        string="Make Contract Indefinite",
        help="Remove the current contract end date when the annex is applied.",
    )
    new_end_date = fields.Date()

    @api.constrains("contract_id", "effective_date", "state")
    def _check_duplicate_effective_date(self):
        for annex in self.filtered(lambda item: item.state != "cancelled"):
            duplicate = self.sudo().search_count(
                [
                    ("id", "!=", annex.id),
                    ("contract_id", "=", annex.contract_id.id),
                    ("effective_date", "=", annex.effective_date),
                    ("state", "!=", "cancelled"),
                ]
            )
            if duplicate:
                raise ValidationError(
                    _(
                        "Only one active annex may exist for a contract on the "
                        "same effective date."
                    )
                )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", "New") == "New":
                vals["name"] = (
                    self.env["ir.sequence"].next_by_code("hr.contract.annex")
                    or "New"
                )
            contract = self.env["hr.contract"].browse(vals.get("contract_id")).exists()
            if contract:
                vals.setdefault("old_wage", contract.wage)
                vals.setdefault("old_job_id", contract.job_id.id)
                vals.setdefault(
                    "old_resource_calendar_id", contract.resource_calendar_id.id
                )
                vals.setdefault("old_contract_type_id", contract.contract_type_id.id)
                vals.setdefault("old_end_date", contract.date_end)
        return super().create(vals_list)

    @api.constrains(
        "contract_id",
        "effective_date",
        "new_end_date",
        "make_indefinite",
    )
    def _check_annex_dates(self):
        for annex in self:
            if not annex.contract_id or not annex.effective_date:
                continue
            if annex.effective_date <= annex.contract_id.date_start:
                raise ValidationError(
                    _("The annex effective date must be after the contract start date.")
                )
            if (
                annex.change_end_date
                and not annex.make_indefinite
                and annex.new_end_date
                and annex.new_end_date < annex.effective_date
            ):
                raise ValidationError(
                    _("The new contract end date cannot precede the annex effective date.")
                )
            current_end = annex.contract_id.date_end
            if current_end and annex.effective_date > current_end + timedelta(days=1):
                raise ValidationError(
                    _(
                        "The annex cannot start after a gap in the contract. "
                        "Create a new contract instead."
                    )
                )

    def _validate_changed_values(self):
        for annex in self:
            if not any(
                [
                    annex.change_wage,
                    annex.change_job,
                    annex.change_schedule,
                    annex.change_contract_type,
                    annex.change_end_date,
                ]
            ):
                raise ValidationError(_("Select at least one contractual change."))
            if annex.change_wage and annex.new_wage <= 0:
                raise ValidationError(_("The new wage must be greater than zero."))
            if annex.change_job and not annex.new_job_id:
                raise ValidationError(_("Select the new job position."))
            if annex.change_schedule and not annex.new_resource_calendar_id:
                raise ValidationError(_("Select the new working schedule."))
            if annex.change_contract_type and not annex.new_contract_type_id:
                raise ValidationError(_("Select the new contract type."))
            if (
                annex.change_end_date
                and not annex.make_indefinite
                and not annex.new_end_date
            ):
                raise ValidationError(
                    _("Enter the new contract end date or mark it as indefinite.")
                )
        return True

    def _capture_current_contract_values(self):
        for annex in self:
            contract = annex.contract_id
            annex.write(
                {
                    "old_wage": contract.wage,
                    "old_job_id": contract.job_id.id,
                    "old_resource_calendar_id": contract.resource_calendar_id.id,
                    "old_contract_type_id": contract.contract_type_id.id,
                    "old_end_date": contract.date_end,
                }
            )

    def _contract_values_to_apply(self):
        self.ensure_one()
        vals = {}
        if self.change_wage:
            vals["wage"] = self.new_wage
        if self.change_job:
            vals["job_id"] = self.new_job_id.id
        if self.change_schedule:
            vals["resource_calendar_id"] = self.new_resource_calendar_id.id
        if self.change_contract_type:
            vals["contract_type_id"] = self.new_contract_type_id.id
        if self.change_end_date:
            vals["date_end"] = False if self.make_indefinite else self.new_end_date
        return vals

    def action_confirm(self):
        self._validate_changed_values()
        today = fields.Date.context_today(self)
        for annex in self:
            if annex.state != "draft":
                continue
            annex.state = "scheduled"
            annex.message_post(
                body=_(
                    "The contract annex was confirmed for %(date)s.",
                    date=annex.effective_date,
                )
            )
            if annex.effective_date <= today:
                annex.action_apply()
        return True

    def action_apply(self):
        self._validate_changed_values()
        today = fields.Date.context_today(self)
        for annex in self:
            if annex.state != "scheduled":
                raise UserError(_("Only scheduled annexes can be applied."))
            if annex.effective_date > today:
                raise UserError(
                    _(
                        "This annex is effective on %(date)s and cannot be applied yet.",
                        date=annex.effective_date,
                    )
                )
            earlier = self.search_count(
                [
                    ("id", "!=", annex.id),
                    ("contract_id", "=", annex.contract_id.id),
                    ("state", "=", "scheduled"),
                    ("effective_date", "<", annex.effective_date),
                ]
            )
            if earlier:
                raise UserError(
                    _("Apply earlier scheduled annexes for this contract first.")
                )

            annex._capture_current_contract_values()
            vals = annex._contract_values_to_apply()
            annex.contract_id.write(vals)
            if annex.change_job and annex.contract_id.state == "open":
                annex.employee_id.sudo().job_id = annex.new_job_id
            annex.write(
                {
                    "state": "applied",
                    "applied_on": fields.Datetime.now(),
                }
            )
            annex.message_post(body=_("The annex changes were applied to the contract."))
        return True

    @api.model
    def _cron_apply_due_annexes(self):
        due_annexes = self.search(
            [
                ("state", "=", "scheduled"),
                ("effective_date", "<=", fields.Date.context_today(self)),
            ],
            order="contract_id, effective_date, id",
        )
        blocked_contract_ids = set()
        for annex in due_annexes:
            if annex.contract_id.id in blocked_contract_ids:
                continue
            try:
                with self.env.cr.savepoint():
                    annex.action_apply()
            except (UserError, ValidationError) as exc:
                blocked_contract_ids.add(annex.contract_id.id)
                _logger.warning("Unable to apply contract annex %s: %s", annex.name, exc)
                annex.message_post(
                    body=_(
                        "The scheduled annex could not be applied automatically: "
                        "%(error)s",
                        error=str(exc),
                    )
                )
        return True

    def action_cancel(self):
        for annex in self:
            if annex.state == "applied":
                raise UserError(
                    _(
                        "An applied annex cannot be cancelled automatically because "
                        "its values have already changed the contract. Create a "
                        "correcting annex instead."
                    )
                )
            annex.state = "cancelled"
        return True

    def action_reset_to_draft(self):
        self.filtered(lambda annex: annex.state == "cancelled").write({"state": "draft"})
        return True

    def action_print_annex(self):
        self.ensure_one()
        return self.env.ref(
            "apiux_contract_annex.action_report_hr_contract_annex"
        ).report_action(self)

    def unlink(self):
        if self.filtered(lambda annex: annex.state == "applied"):
            raise UserError(_("Applied annexes cannot be deleted."))
        return super().unlink()
