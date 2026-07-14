from odoo import fields, models


class hr_isapre(models.Model):
    _name = 'hr.isapre'
    _description = 'Isapres'
    
    codigo = fields.Char('Codigo', required=True)
    name = fields.Char('Nombre', required=True)
    rut = fields.Char('RUT', required=True)
