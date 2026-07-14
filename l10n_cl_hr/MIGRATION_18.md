# Odoo 18 Community migration notes

This is a technical migration of the original Odoo 12 module to Odoo 18 Community.

## Required addons

Install the OCA Payroll 18.0 repository and ensure these addons are available:

- `payroll`
- `payroll_account`
- Odoo core `l10n_cl`

Python requirements are listed in `requirements.txt`.

## Main changes

- Replaced Odoo 12 `hr_payroll` / `hr_payroll_account` dependencies with OCA `payroll` / `payroll_account`.
- Migrated removed ORM decorators and multi-create behavior.
- Migrated XML views from `attrs`/`states`, `tree`, and `view_type` syntax.
- Updated OCA payroll view, report, menu, model and security external IDs.
- Ported calendar-day leave calculation to Odoo 18 `_get_durations`.
- Updated Chilean partner identification fields for Odoo 18 `l10n_cl`.
- Removed obsolete `decimal.precision` records.
- Added ACLs for the transient report/export wizards.

## Validation still required

This archive has static Python/XML validation, but was not installed against a live Odoo database in this environment. Before production use, validate:

1. A clean install on Odoo 18 Community with the current OCA Payroll 18.0 branch.
2. Every salary rule against current Chilean legislation and your accounting policy.
3. Previred export against the current Previred file specification.
4. The external indicator scraper: the Previred page layout can change independently of Odoo.
5. Payroll book SQL/report totals with representative migrated data.

Use a test database and compare several historical payroll periods against known results before production rollout.


## 18.0.1.0.1

- Fixed the `hr.leave.type` form inheritance for Odoo 18.
- Replaced the removed `unpaid` view anchor with `include_public_holidays_in_duration`.
