from dateutil.relativedelta import relativedelta

from odoo import _, api, fields, models
from odoo.exceptions import AccessError


class HrPayslip(models.Model):
    _inherit = "hr.payslip"

    payslip_visible = fields.Boolean(
        string="Published to Employee",
        default=False,
        copy=False,
        index=True,
        tracking=True,
        help="When enabled, the linked employee user may see this payslip.",
    )
    employee_name_for_payslip = fields.Char(
        string="Employee",
        related="employee_id.name",
        store=True,
        readonly=True,
        index=True,
        help="Stored employee name used by the restricted self-service view and report.",
    )
    employee_user_id = fields.Many2one(
        "res.users",
        string="Employee User",
        related="employee_id.user_id",
        store=True,
        readonly=True,
        index=True,
    )
    published_line_ids = fields.One2many(
        "hr.payslip.line",
        compute="_compute_published_line_ids",
        string="Published Payslip Lines",
        help="Only salary-rule lines marked to appear on the payslip.",
    )
    previous_taxable_payslip_id = fields.Many2one(
        "hr.payslip",
        string="Previous Taxable Payslip",
        compute="_compute_previous_taxable_base",
        store=False,
    )
    previous_taxable_base = fields.Monetary(
        string="Previous Taxable Base",
        compute="_compute_previous_taxable_base",
        currency_field="company_currency_id",
        store=False,
        help=(
            "Value of salary-rule code TOTIM from the nearest preceding 30-day "
            "payslip. This preserves the legacy SIS reference information."
        ),
    )
    company_currency_id = fields.Many2one(
        "res.currency",
        related="company_id.currency_id",
        readonly=True,
    )

    @api.depends("line_ids", "line_ids.appears_on_payslip")
    def _compute_published_line_ids(self):
        for slip in self:
            slip.published_line_ids = slip.line_ids.filtered("appears_on_payslip")

    @api.depends("employee_id", "date_from", "date_to")
    def _compute_previous_taxable_base(self):
        Payslip = self.env["hr.payslip"]
        for slip in self:
            slip.previous_taxable_payslip_id = False
            slip.previous_taxable_base = 0.0
            if not slip.employee_id or not slip.date_from:
                continue
            previous = Payslip.search(
                [
                    ("id", "!=", slip.id),
                    ("employee_id", "=", slip.employee_id.id),
                    ("state", "in", ["verify", "done"]),
                    ("date_to", "<", slip.date_from),
                    ("date_from", ">=", slip.date_from - relativedelta(days=45)),
                ],
                order="date_to desc, id desc",
                limit=1,
            )
            if not previous:
                continue
            duration = (previous.date_to - previous.date_from).days + 1
            if duration != 30:
                continue
            line = previous.line_ids.filtered(lambda item: item.code == "TOTIM")[:1]
            slip.previous_taxable_payslip_id = previous
            slip.previous_taxable_base = line.total if line else 0.0

    def _check_payroll_publication_access(self):
        if not self.env.user.has_group("payroll.group_payroll_user"):
            raise AccessError(_("Only payroll users may publish or unpublish payslips."))

    def action_publish_to_employee(self):
        self._check_payroll_publication_access()
        self.write({"payslip_visible": True})
        return True

    def action_unpublish_from_employee(self):
        self._check_payroll_publication_access()
        self.write({"payslip_visible": False})
        return True

    def action_print_protected_payslip(self):
        self.ensure_one()
        is_payroll_user = self.env.user.has_group("payroll.group_payroll_user")
        is_owner = self.employee_user_id == self.env.user
        if not is_payroll_user and (not is_owner or not self.payslip_visible):
            raise AccessError(_("You may only print your own published payslips."))
        self.employee_id._ensure_payslip_password()
        return self.env.ref(
            "apiux_payslip_publication.action_report_protected_payslip"
        ).report_action(self)
