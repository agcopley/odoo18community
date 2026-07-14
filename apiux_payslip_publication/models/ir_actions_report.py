import io

from odoo import _, models
from odoo.exceptions import UserError
from odoo.tools.pdf import PdfFileReader, PdfFileWriter


class IrActionsReport(models.Model):
    _inherit = "ir.actions.report"

    def _render_qweb_pdf(self, report_ref, res_ids=None, data=None):
        pdf_content, report_type = super()._render_qweb_pdf(
            report_ref, res_ids=res_ids, data=data
        )
        report = self._get_report(report_ref)
        if report.report_name != "apiux_payslip_publication.report_protected_payslip":
            return pdf_content, report_type
        if report_type != "pdf":
            return pdf_content, report_type
        ids = [res_ids] if isinstance(res_ids, int) else list(res_ids or [])
        if len(ids) != 1:
            raise UserError(
                _("Protected payslips must be generated one employee at a time.")
            )
        payslip = self.env["hr.payslip"].browse(ids[0]).exists()
        if not payslip:
            raise UserError(_("The payslip no longer exists."))
        payslip.employee_id._ensure_payslip_password()
        password = payslip.employee_id.sudo().payslip_password
        if not password:
            raise UserError(_("No payslip PDF password is configured for the employee."))

        source = io.BytesIO(pdf_content)
        destination = io.BytesIO()
        reader = PdfFileReader(source, strict=False)
        writer = PdfFileWriter()
        writer.appendPagesFromReader(reader)
        writer.encrypt(password)
        writer.write(destination)
        return destination.getvalue(), "pdf"
