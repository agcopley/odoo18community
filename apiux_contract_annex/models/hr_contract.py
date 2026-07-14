from odoo import _, fields, models


class HrContract(models.Model):
    _inherit = "hr.contract"

    annex_ids = fields.One2many(
        "hr.contract.annex",
        "contract_id",
        string="Contract Annexes",
    )
    annex_count = fields.Integer(compute="_compute_annex_count")

    def _compute_annex_count(self):
        for contract in self:
            contract.annex_count = len(contract.annex_ids)

    def action_open_annexes(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id(
            "apiux_contract_annex.action_hr_contract_annex"
        )
        action.update(
            {
                "domain": [("contract_id", "=", self.id)],
                "context": {"default_contract_id": self.id},
            }
        )
        return action

    def action_create_annex(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Create Contract Annex"),
            "res_model": "hr.contract.annex.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_contract_id": self.id},
        }
