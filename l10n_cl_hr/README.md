# Chilean Payroll & Human Resources — Odoo 18 Community

Technical migration of the original Odoo 12 `l10n_cl_hr` addon for Odoo 18 Community.

## Dependencies

- Odoo 18 Community addon `l10n_cl`
- OCA Payroll 18.0 addons `payroll` and `payroll_account`
- Python package `beautifulsoup4`

Add the OCA Payroll 18.0 repository and this addon directory to `addons_path`, install the Python requirement, update the Apps list, and install **Chilean Payroll & Human Resources**.

## Included functionality

- Chilean payroll structure and salary rules
- AFP, Isapre, APV, CCAF and mutual configuration
- Monthly statutory indicator records
- Chilean contract and employee fields
- Payslip and payroll-batch extensions
- Payroll book PDF report
- Previred text export
- Calendar-day leave option

## Important validation

The technical code and XML were migrated, but the statutory formulas, historical seed data, Previred file layout and external Previred HTML scraper must be validated against current Chilean requirements before production use. Test representative payroll periods against known approved calculations.

See `MIGRATION_18.md` for the migration scope and validation checklist.
