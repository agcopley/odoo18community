# APIUX Nómina migration for Odoo 18 Community

This bundle migrates the first three functional areas of the legacy Odoo 8
`apiux_nomina` addon and deliberately excludes APV functionality.

## Addons

1. `apiux_payslip_publication`
   - Individual and batch payslip publication.
   - Employee self-service access to the employee's own published payslips.
   - Password-protected PDF generation.
   - Exclusion of employees already processed in another batch for the same period.
   - Previous 30-day `TOTIM` taxable-base reference.

2. `apiux_hr_workforce`
   - Staff/outsourcing classification.
   - Account executive assignment for outsourcing employees.
   - Induction tracking.
   - Linked/unlinked and resigned flags.
   - AFP-month information and contract-continuity indicators.

3. `apiux_contract_annex`
   - Dedicated, auditable contract-annex records.
   - Wage, job, schedule, contract-type and end-date changes.
   - Effective-date scheduling and controlled application to the original contract.
   - Generic contract-annex PDF.

## Dependencies

- Odoo 18 Community
- OCA Payroll 18.0 (`payroll`, `payroll_account`)
- Migrated `l10n_cl_hr` 18.0 addon

## Excluded

APV institutions/fields, leave approval workflows, settlements/finiquitos, Docux
integration, generated-document signature workflows, and the unsafe public report
endpoint from the Odoo 8 module.

## Functional review

The annex PDF is a generic technical migration, not Chilean legal advice. Review its
wording with payroll/legal specialists before production use.

## Password security note

RUT-derived passwords are predictable and are retained only for compatibility with the legacy process. For production, consider replacing this policy with random passwords delivered through a separate secure channel.
