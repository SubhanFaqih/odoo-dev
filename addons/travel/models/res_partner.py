from odoo import api, fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    is_travel_customer = fields.Boolean(string="Travel Customer", default=False)
    is_airline = fields.Boolean(string="Airlines", default=False)
    is_hotel = fields.Boolean(string="Hotel", default=False)

    # Additional Information
    no_ktp = fields.Char(string="No. KTP")
    gender = fields.Selection(
        [("male", "Laki - Laki"), ("female", "Perempuan")],
        string="Jenis Kelamin",
    )
    father_name = fields.Char(string="Nama Ayah")
    mother_name = fields.Char(string="Nama Ibu")
    father_job = fields.Char(string="Pekerjaan Ayah")
    mother_job = fields.Char(string="Pekerjaan Ibu")
    birth_place = fields.Char(string="Tempat Lahir")
    birth_date = fields.Date(string="Tanggal Lahir")
    education = fields.Selection(
        [
            ("sd", "SD"),
            ("smp", "SMP"),
            ("sma", "SMA/SMK"),
            ("d3", "D3"),
            ("s1", "S1"),
            ("s2", "S2"),
            ("s3", "S3"),
        ],
        string="Pendidikan",
    )
    blood_type = fields.Selection(
        [("a", "A"), ("b", "B"), ("ab", "AB"), ("o", "O")],
        string="Golongan Darah",
    )
    marital_status = fields.Selection(
        [
            ("single", "Single"),
            ("married", "Married"),
            ("divorced", "Divorced"),
            ("widowed", "Widowed"),
        ],
        string="Status Hubungan",
    )
    shirt_size = fields.Selection(
        [
            ("s", "S"),
            ("m", "M"),
            ("l", "L"),
            ("xl", "XL"),
            ("xxl", "XXL"),
            ("xxxl", "XXXL"),
        ],
        string="Ukuran Baju",
    )

    # Passpor Information
    passport_number = fields.Char(string="No. Passpor")
    passport_name = fields.Char(string="Nama Passpor")
    passport_issue_date = fields.Date(string="Tanggal Berlaku")
    passport_expiry = fields.Date(string="Tanggal Expired")
    immigration_office = fields.Char(string="Imigrasi")

    # Scan Document
    scan_passport = fields.Image(string="Scan Passpor")
    scan_marriage_book = fields.Image(string="Scan Buku Nikah")
    scan_ktp = fields.Image(string="Scan KTP")
    scan_kk = fields.Image(string="Scan Kartu Keluarga")

    _check_airline_not_hotel = models.Constraint(
        "CHECK (NOT (is_airline AND is_hotel))",
        "Partner tidak boleh menjadi Airlines dan Hotel sekaligus.",
    )

    @api.onchange("is_airline")
    def _onchange_is_airline(self):
        if self.is_airline:
            self.is_hotel = False

    @api.onchange("is_hotel")
    def _onchange_is_hotel(self):
        if self.is_hotel:
            self.is_airline = False
