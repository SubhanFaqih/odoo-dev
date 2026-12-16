from odoo import fields, models


class MrpBom(models.Model):
    _inherit = "mrp.bom"

    is_travel_package = fields.Boolean(string="Paket Produk Travel", default=False)
    package_destination = fields.Char(string="Destinasi")
    package_duration_days = fields.Integer(string="Durasi (Hari)")
