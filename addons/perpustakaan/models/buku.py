from odoo import api, fields, models


class PerpustakaanBuku(models.Model):
    _name = 'perpustakaan.buku'
    _description = 'Buku Perpustakaan'
    _inherit = ('mail.thread', 'mail.activity.mixin')
    _order = 'name'

    name = fields.Char(string='Judul', required=True, tracking=True)
    kode = fields.Char(string='Kode Buku', copy=False)
    penulis = fields.Char(string='Penulis')
    penerbit = fields.Char(string='Penerbit')
    tahun_terbit = fields.Integer(string='Tahun Terbit')
    kategori_id = fields.Many2one('perpustakaan.kategori', string='Kategori')
    stok = fields.Integer(string='Stok', default=1)
    stok_tersedia = fields.Integer(
        string='Tersedia',
        compute='_compute_stok_tersedia',
        store=True,
    )
    sampul = fields.Image(string='Sampul', max_width=512, max_height=512)
    deskripsi = fields.Text(string='Deskripsi')
    active = fields.Boolean(default=True)
    peminjaman_ids = fields.One2many(
        'perpustakaan.peminjaman',
        'buku_id',
        string='Riwayat Peminjaman',
    )

    _kode_uniq = models.Constraint('UNIQUE(kode)', 'Kode buku harus unik!')

    @api.depends('stok', 'peminjaman_ids.state')
    def _compute_stok_tersedia(self):
        for rec in self:
            dipinjam = len(
                rec.peminjaman_ids.filtered_domain([('state', '=', 'dipinjam')])
            )
            rec.stok_tersedia = rec.stok - dipinjam


class PerpustakaanKategori(models.Model):
    _name = 'perpustakaan.kategori'
    _description = 'Kategori Buku'

    name = fields.Char(string='Nama Kategori', required=True)
