from odoo import _, api, fields, models
from odoo.exceptions import UserError


class HrContractAnnexWizard(models.TransientModel):
    _name = "hr.contract.annex.wizard"
    _description = "Create Contract Annex"

    contract_id = fields.Many2one("hr.contract", required=True, readonly=True)
    employee_id = fields.Many2one(related="contract_id.employee_id", readonly=True)
    company_id = fields.Many2one(related="contract_id.company_id", readonly=True)
    currency_id = fields.Many2one(related="company_id.currency_id", readonly=True)
    effective_date = fields.Date(required=True, default=fields.Date.context_today)
    motive = fields.Char(string="Reason", required=True)
    notes = fields.Html()
    confirm_immediately = fields.Boolean(string="Confirm After Creation", default=True)

    change_wage = fields.Boolean()
    new_wage = fields.Monetary(currency_field="currency_id")
    change_job = fields.Boolean()
    new_job_id = fields.Many2one(
        "hr.job",
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )
    change_schedule = fields.Boolean()
    new_resource_calendar_id = fields.Many2one(
        "resource.calendar",
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )
    change_contract_type = fields.Boolean()
    new_contract_type_id = fields.Many2one("hr.contract.type")
    change_end_date = fields.Boolean()
    make_indefinite = fields.Boolean()
    new_end_date = fields.Date()

    @api.model
    def default_get(self, field_list):
        values = super().default_get(field_list)
        contract = self.env["hr.contract"].browse(values.get("contract_id")).exists()
        if contract:
            values.update(
                {
                    "new_wage": contract.wage,
                    "new_job_id": contract.job_id.id,
                    "new_resource_calendar_id": contract.resource_calendar_id.id,
                    "new_contract_type_id": contract.contract_type_id.id,
                    "new_end_date": contract.date_end,
                }
            )
        return values

    @api.onchange("contract_id")
    def _onchange_contract_id(self):
        for wizard in self:
            if wizard.contract_id:
                wizard.new_wage = wizard.contract_id.wage
                wizard.new_job_id = wizard.contract_id.job_id
                wizard.new_resource_calendar_id = wizard.contract_id.resource_calendar_id
                wizard.new_contract_type_id = wizard.contract_id.contract_type_id
                wizard.new_end_date = wizard.contract_id.date_end

    def action_create_annex(self):
        self.ensure_one()
        if not any(
            [
                self.change_wage,
                self.change_job,
                self.change_schedule,
                self.change_contract_type,
                self.change_end_date,
            ]
        ):
            raise UserError(_("Select at least one contractual change."))
        annex = self.env["hr.contract.annex"].create(
            {
                "contract_id": self.contract_id.id,
                "effective_date": self.effective_date,
                "motive": self.motive,
                "notes": self.notes,
                "change_wage": self.change_wage,
                "new_wage": self.new_wage,
                "change_job": self.change_job,
                "new_job_id": self.new_job_id.id,
                "change_schedule": self.change_schedule,
                "new_resource_calendar_id": self.new_resource_calendar_id.id,
                "change_contract_type": self.change_contract_type,
                "new_contract_type_id": self.new_contract_type_id.id,
                "change_end_date": self.change_end_date,
                "make_indefinite": self.make_indefinite,
                "new_end_date": self.new_end_date,
            }
        )
        if self.confirm_immediately:
            annex.action_confirm()
        return {
            "type": "ir.actions.act_window",
            "name": _("Contract Annex"),
            "res_model": "hr.contract.annex",
            "res_id": annex.id,
            "view_mode": "form",
            "target": "current",
        }
