from odoo import fields, models


class PerpustakaanAnggota(models.Model):
    _name = "perpustakaan.anggota"
    _description = "Anggota Perpustakaan"
    _inherits = {"res.partner": "partner_id"}

    partner_id = fields.Many2one(
        "res.partner",
        required=True,
        ondelete="cascade",
    )
    nomor_anggota = fields.Char(string="Nomor Anggota", copy=False)
    tanggal_daftar = fields.Date(
        string="Tanggal Daftar",
        default=fields.Date.context_today,
    )
    peminjaman_ids = fields.One2many(
        "perpustakaan.peminjaman",
        "anggota_id",
        string="Riwayat Peminjaman",
    )
