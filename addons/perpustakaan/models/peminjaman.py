from datetime import timedelta

from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError

DENDA_PER_HARI = 1000


class PerpustakaanPeminjaman(models.Model):
    _name = "perpustakaan.peminjaman"
    _description = "Peminjaman Buku"
    _inherit = ("mail.thread", "mail.activity.mixin")
    _order = "id desc"

    name = fields.Char(string="Nomor", readonly=True, copy=False, default="Baru")
    anggota_id = fields.Many2one(
        "perpustakaan.anggota",
        string="Anggota",
        required=True,
        tracking=True,
    )
    buku_id = fields.Many2one(
        "perpustakaan.buku",
        string="Buku",
        required=True,
        tracking=True,
    )
    tanggal_pinjam = fields.Date(default=fields.Date.context_today, required=True)
    durasi_hari = fields.Integer(string="Durasi (hari)", default=7)
    tanggal_jatuh_tempo = fields.Date(compute="_compute_jatuh_tempo", store=True)
    tanggal_kembali = fields.Date(readonly=True)
    denda = fields.Float(compute="_compute_denda", store=True)
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("dipinjam", "Dipinjam"),
            ("kembali", "Dikembalikan"),
            ("batal", "Dibatalkan"),
        ],
        default="draft",
        tracking=True,
        copy=False,
    )
    catatan = fields.Text()

    # ---- COMPUTE ----
    @api.depends("tanggal_pinjam", "durasi_hari")
    def _compute_jatuh_tempo(self):
        for rec in self:
            rec.tanggal_jatuh_tempo = (
                rec.tanggal_pinjam + timedelta(days=rec.durasi_hari)
                if rec.tanggal_pinjam
                else False
            )

    @api.depends("tanggal_jatuh_tempo", "tanggal_kembali", "state")
    def _compute_denda(self):
        for rec in self:
            rec.denda = 0.0
            if (
                rec.state == "kembali"
                and rec.tanggal_kembali
                and rec.tanggal_jatuh_tempo
            ):
                telat = (rec.tanggal_kembali - rec.tanggal_jatuh_tempo).days
                rec.denda = max(telat, 0) * DENDA_PER_HARI

    # ---- ONCHANGE ----
    @api.onchange("durasi_hari")
    def _onchange_durasi(self):
        if self.durasi_hari and self.durasi_hari > 30:
            return {
                "warning": {
                    "title": "Perhatian",
                    "message": "Durasi lebih dari 30 hari tidak lazim.",
                }
            }

    # ---- CONSTRAINT PYTHON ----
    @api.constrains("durasi_hari")
    def _check_durasi(self):
        for rec in self:
            if rec.durasi_hari <= 0:
                raise ValidationError(self.env._("Durasi harus lebih dari 0 hari."))

    # ---- CRUD OVERRIDE ----
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", "Baru") == "Baru":
                vals["name"] = (
                    self.env["ir.sequence"].next_by_code("perpustakaan.peminjaman")
                    or "Baru"
                )
        return super().create(vals_list)

    # ---- TOMBOL AKSI ----
    def action_konfirmasi(self):
        for rec in self:
            if rec.buku_id.stok_tersedia <= 0:
                raise UserError(self.env._('Stok buku "%s" habis.', rec.buku_id.name))
            rec.state = "dipinjam"

    def action_kembalikan(self):
        self.write(
            {
                "state": "kembali",
                "tanggal_kembali": fields.Date.context_today(self),
            }
        )

    def action_batal(self):
        self.write({"state": "batal"})

    def action_draft(self):
        self.write({"state": "draft"})

    # ---- CRON ----
    @api.model
    def _cron_cek_keterlambatan(self):
        telat = self.search(
            [
                ("state", "=", "dipinjam"),
                ("tanggal_jatuh_tempo", "<", fields.Date.context_today(self)),
            ]
        )
        for rec in telat:
            rec.message_post(body="Peminjaman ini sudah melewati jatuh tempo.")
