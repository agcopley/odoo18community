from odoo import fields, models


class hr_mutualidad(models.Model):
    _name = 'hr.mutual'
    _description = 'Mutualidad'
    
    codigo = fields.Char('Codigo', required=True)
    name = fields.Char('Nombre', required=True)
