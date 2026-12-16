from odoo import fields, models


class PerpustakaanPerpanjangWizard(models.TransientModel):
    _name = 'perpustakaan.perpanjang.wizard'
    _description = 'Wizard Perpanjang Peminjaman'

    peminjaman_id = fields.Many2one('perpustakaan.peminjaman', required=True)
    tambahan_hari = fields.Integer(string='Tambahan Hari', default=7, required=True)

    def action_perpanjang(self):
        self.ensure_one()
        self.peminjaman_id.durasi_hari += self.tambahan_hari
        self.peminjaman_id.message_post(
            body=f'Diperpanjang {self.tambahan_hari} hari.'
        )
        return {'type': 'ir.actions.act_window_close'}
