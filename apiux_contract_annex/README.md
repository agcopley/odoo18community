# APIUX Contract Annexes

Odoo 18 no longer permits the legacy strategy of representing each annex as an
overlapping employee contract. This addon therefore uses a dedicated
`hr.contract.annex` model.

A contract manager can prepare changes to wage, job position, working schedule,
contract type or contract end date. Confirming a future annex schedules it; a daily
cron applies due annexes in chronological order. Annexes effective today or earlier
are applied immediately. Old values are captured immediately before application,
and applied annexes remain as an audit record.

The included PDF is a generic annex document and requires Chilean legal review
before production use. APV fields and institutions are intentionally excluded.
