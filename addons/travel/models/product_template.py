from odoo import fields, models


class ProductTemplate(models.Model):
    _inherit = "product.template"

    is_travel_product = fields.Boolean(string="Produk Travel", default=False)
    travel_category = fields.Selection(
        [
            ("ticket", "Tiket"),
            ("hotel", "Hotel"),
            ("visa", "Visa"),
            ("other", "Lainnya"),
        ],
        string="Kategori Travel",
    )
