from odoo import fields, models


class HrLeaveType(models.Model):
    _inherit = "hr.leave.type"

    is_continued = fields.Boolean("Contar días corridos", help="Incluye fines de semana en la duración de la ausencia")


class HrLeave(models.Model):
    _inherit = "hr.leave"

    def _get_durations(self, check_leave_type=True, resource_calendar=None):
        durations = super()._get_durations(
            check_leave_type=check_leave_type,
            resource_calendar=resource_calendar,
        )
        for leave in self.filtered(lambda rec: rec.holiday_status_id.is_continued):
            if not leave.date_from or not leave.date_to:
                continue
            date_from = leave.request_date_from or leave.date_from.date()
            date_to = leave.request_date_to or leave.date_to.date()
            days = max((date_to - date_from).days + 1, 0)
            calendar = resource_calendar or leave.resource_calendar_id
            hours_per_day = calendar.hours_per_day if calendar else 8.0
            durations[leave.id] = (days, days * hours_per_day)
        return durations
