# APIUX Payslip Publication — Odoo 18

This addon migrates the payslip-publication part of the legacy Odoo 8
`apiux_nomina` module.

Included:

- Publish or unpublish individual payslips and complete payroll batches.
- Read-only employee self-service menu for published payslips.
- Per-employee password generation based on Chilean RUT where available.
- Password-protected PDF output for one payslip at a time.
- Optional exclusion of employees already processed in another batch for the
  same company and exact date range.
- Legacy previous-period `TOTIM` reference fields.

Security:

- Assign the **Employee Payslip Self-Service** group to users who require access.
- Record rules limit each such user to published payslips linked through
  `hr.employee.user_id`.
- The password is visible only to HR managers.

The protected report is intentionally single-record only, because different
employees require different encryption passwords.

## Password security note

RUT-derived passwords are predictable and are retained only for compatibility with the legacy process. For production, consider replacing this policy with random passwords delivered through a separate secure channel.
