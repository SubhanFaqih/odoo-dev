from odoo import fields, models


class ResPartner(models.Model):
    _inherit = 'res.partner'

    is_anggota_perpustakaan = fields.Boolean(string='Anggota Perpustakaan')
