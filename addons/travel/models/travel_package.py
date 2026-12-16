from odoo import api, Command, fields, models
from odoo.exceptions import UserError, ValidationError


class TravelPackage(models.Model):
    _name = "travel.package"
    _description = "Travel Package"
    _inherit = ["mail.thread", "mail.activity.mixin"]

    name = fields.Char(
        string="Reference",
        required=True,
        copy=False,
        readonly=True,
        default="-",
    )
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("confirm", "Confirmed"),
            ("done", "Done"),
        ],
        string="Status",
        default="draft",
        required=True,
        tracking=True,
    )
    departure_date = fields.Date(string="Tanggal Berangkat", tracking=True)
    return_date = fields.Date(string="Tanggal Kembali", tracking=True)
    product_id = fields.Many2one(
        "product.product",
        string="Sale",
        check_company=True,
        tracking=True,
    )
    package_id = fields.Many2one(
        "product.product",
        string="Package",
        domain="[('bom_ids', '!=', False)]",
        check_company=True,
        tracking=True,
    )
    quota = fields.Integer(string="Quota", default=0, tracking=True)
    remaining_quota = fields.Integer(
        string="Remaining Quota",
        compute="_compute_quota",
        store=True,
    )
    quota_progress = fields.Float(
        string="Quota Progress",
        compute="_compute_quota",
        store=True,
    )
    hotel_line_ids = fields.One2many(
        "travel.hotel.line",
        "travel_package_id",
        string="Hotel Lines",
    )
    airline_line_ids = fields.One2many(
        "travel.airline.line",
        "travel_package_id",
        string="Airline Lines",
    )
    schedule_line_ids = fields.One2many(
        "travel.schedule.line",
        "travel_package_id",
        string="Schedule Lines",
    )
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        default=lambda self: self.env.company,
        required=True,
    )
    currency_id = fields.Many2one(
        "res.currency",
        related="company_id.currency_id",
        readonly=True,
    )
    hpp_line_ids = fields.One2many(
        "travel.hpp.line",
        "travel_package_id",
        string="HPP Lines",
    )
    manifest_line_ids = fields.One2many(
        "travel.manifest.line",
        "travel_package_id",
        string="Manifest",
    )
    sale_order_ids = fields.One2many(
        "sale.order",
        "travel_package_id",
        string="Sales Orders",
    )
    sale_order_count = fields.Integer(
        string="Sales Orders Count",
        compute="_compute_sale_order_count",
    )
    total_cost = fields.Monetary(
        string="Total Cost",
        currency_field="currency_id",
        compute="_compute_total_cost",
        store=True,
    )

    _check_quota_non_negative = models.Constraint(
        "CHECK (quota >= 0)",
        "Quota tidak boleh bernilai negatif.",
    )

    @api.depends("hpp_line_ids.subtotal")
    def _compute_total_cost(self):
        for rec in self:
            rec.total_cost = sum(rec.hpp_line_ids.mapped("subtotal"))

    @api.onchange("package_id")
    def _onchange_package_id(self):
        if not self.package_id:
            self.hpp_line_ids = [Command.clear()]
            return
        bom = (
            self.env["mrp.bom"]._bom_find(self.package_id, company_id=self.company_id.id).get(self.package_id)
            or self.package_id.bom_ids[:1]
        )
        self.hpp_line_ids = [Command.clear()] + [
            Command.create({
                "product_id": line.product_id.id,
                "quantity": line.product_qty,
                "uom_id": line.uom_id.id,
                "unit_price": line.product_id.standard_price,
            })
            for line in bom.bom_line_ids
        ]

    @api.depends("name", "product_id.name")
    def _compute_display_name(self):
        for rec in self:
            if rec.product_id:
                rec.display_name = f"{rec.name} - {rec.product_id.name}"
            else:
                rec.display_name = rec.name

    @api.depends("quota", "manifest_line_ids")
    def _compute_quota(self):
        for rec in self:
            filled = len(rec.manifest_line_ids)
            rec.remaining_quota = max(rec.quota - filled, 0)
            rec.quota_progress = (filled / rec.quota * 100.0) if rec.quota else 0.0

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", "-") in ("-", False, ""):
                vals["name"] = self.env["ir.sequence"].next_by_code("travel.package") or "-"
        return super().create(vals_list)

    @api.depends("sale_order_ids")
    def _compute_sale_order_count(self):
        for rec in self:
            rec.sale_order_count = len(rec.sale_order_ids)

    def action_view_sale_orders(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Sales Orders",
            "res_model": "sale.order",
            "view_mode": "list,kanban,form",
            "domain": [("travel_package_id", "=", self.id)],
            "context": {"default_travel_package_id": self.id},
        }

    def action_update_jamaah(self):
        for rec in self:
            if rec.state != "confirm":
                raise UserError(self.env._("Update Jamaah hanya dapat dilakukan pada Travel Package berstatus Confirmed."))
            confirmed_orders = rec.sale_order_ids.filtered(lambda o: o.state == "sale")
            so_manifests = confirmed_orders.mapped("manifest_line_ids")
            if len(so_manifests) > rec.quota:
                raise UserError(
                    self.env._(
                        "Total jamaah dari Sales Order Confirmed (%s) melebihi Quota (%s).",
                        len(so_manifests),
                        rec.quota,
                    )
                )
            seen_partners = set()
            for line in so_manifests:
                if line.partner_id.id in seen_partners:
                    raise UserError(
                        self.env._(
                            "Jamaah '%s' tercatat ganda pada Sales Order untuk paket ini.",
                            line.partner_id.display_name,
                        )
                    )
                seen_partners.add(line.partner_id.id)
            # Lepas baris manifest yang SO-nya sudah tidak Confirmed
            stale_lines = rec.manifest_line_ids.filtered(lambda m: m.sale_order_id not in confirmed_orders)
            if stale_lines:
                stale_lines.write({"travel_package_id": False})
            for line in so_manifests:
                vals = {}
                if line.travel_package_id.id != rec.id:
                    vals["travel_package_id"] = rec.id
                if not line.agent_id and line.sale_order_id.partner_id:
                    vals["agent_id"] = line.sale_order_id.partner_id.id
                if vals:
                    line.write(vals)

    def action_confirm(self):
        for rec in self:
            if not rec.product_id or not rec.departure_date or not rec.return_date:
                raise UserError(self.env._("Sale, Tanggal Berangkat, dan Tanggal Kembali wajib diisi sebelum Confirm."))
            if rec.quota <= 0:
                raise UserError(self.env._("Quota harus lebih besar dari 0 sebelum Confirm."))
            if rec.state == "draft":
                rec.state = "confirm"

    def action_done(self):
        for rec in self:
            if rec.state == "confirm":
                rec.state = "done"

    def action_draft(self):
        for rec in self:
            if rec.manifest_line_ids:
                raise UserError(
                    self.env._("Travel Package tidak bisa di-reset ke Draft karena sudah memiliki data Manifest Jamaah.")
                )
            if rec.state == "confirm":
                rec.state = "draft"

    def unlink(self):
        for rec in self:
            if rec.state != "draft":
                raise UserError(self.env._("Hanya Travel Package berstatus Draft yang dapat dihapus."))
        return super().unlink()

    @api.constrains("quota")
    def _check_quota(self):
        for rec in self:
            if rec.quota < 0:
                raise ValidationError(self.env._("Quota tidak boleh bernilai negatif."))

    def action_export_manifest_xlsx(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_url",
            "url": f"/travel/manifest_xlsx/{self.id}",
            "target": "self",
        }

    @api.constrains("departure_date", "return_date")
    def _check_dates(self):
        for rec in self:
            if rec.departure_date and rec.return_date and rec.return_date < rec.departure_date:
                raise ValidationError(self.env._("Tanggal Kembali tidak boleh lebih awal dari Tanggal Berangkat."))


class TravelHotelLine(models.Model):
    _name = "travel.hotel.line"
    _description = "Travel Hotel Line"

    travel_package_id = fields.Many2one(
        "travel.package",
        string="Travel Package",
        ondelete="cascade",
        required=True,
        index=True,
    )
    partner_id = fields.Many2one(
        "res.partner",
        string="Nama Hotel",
        domain="[('is_hotel', '=', True)]",
        required=True,
        index=True,
    )
    check_in_date = fields.Date(string="Check In Hotel")
    check_out_date = fields.Date(string="Check Out Hotel")
    city = fields.Char(
        string="Kota",
        related="partner_id.city",
        readonly=False,
        store=True,
    )

    @api.constrains("check_in_date", "check_out_date")
    def _check_hotel_dates(self):
        for rec in self:
            if rec.check_in_date and rec.check_out_date and rec.check_out_date < rec.check_in_date:
                raise ValidationError(self.env._("Check Out Hotel tidak boleh lebih awal dari Check In Hotel."))


class TravelAirlineLine(models.Model):
    _name = "travel.airline.line"
    _description = "Travel Airline Line"

    travel_package_id = fields.Many2one(
        "travel.package",
        string="Travel Package",
        ondelete="cascade",
        required=True,
        index=True,
    )
    partner_id = fields.Many2one(
        "res.partner",
        string="Nama Airline",
        domain="[('is_airline', '=', True)]",
        required=True,
        index=True,
    )
    departure_date = fields.Date(string="Tanggal Berangkat")
    origin_city = fields.Char(string="Kota Asal")
    destination_city = fields.Char(string="Kota Tujuan")


class TravelScheduleLine(models.Model):
    _name = "travel.schedule.line"
    _description = "Travel Schedule Line"

    travel_package_id = fields.Many2one(
        "travel.package",
        string="Travel Package",
        ondelete="cascade",
        required=True,
        index=True,
    )
    name = fields.Char(string="Nama Kegiatan", required=True)
    activity_date = fields.Date(string="Tanggal Kegiatan")


class TravelHppLine(models.Model):
    _name = "travel.hpp.line"
    _description = "Travel HPP Line"

    travel_package_id = fields.Many2one(
        "travel.package",
        string="Travel Package",
        ondelete="cascade",
        required=True,
        index=True,
    )
    currency_id = fields.Many2one(
        "res.currency",
        related="travel_package_id.currency_id",
        readonly=True,
    )
    product_id = fields.Many2one(
        "product.product",
        string="Barang",
        required=True,
    )
    quantity = fields.Float(string="Quantity", default=1.0)
    uom_id = fields.Many2one("uom.uom", string="Unit(s)")
    unit_price = fields.Monetary(
        string="Unit Price",
        currency_field="currency_id",
    )
    subtotal = fields.Monetary(
        string="Subtotal",
        currency_field="currency_id",
        compute="_compute_subtotal",
        store=True,
    )

    @api.depends("quantity", "unit_price")
    def _compute_subtotal(self):
        for rec in self:
            rec.subtotal = rec.quantity * rec.unit_price

    @api.onchange("product_id")
    def _onchange_product_id(self):
        if self.product_id:
            self.uom_id = self.product_id.uom_id
            self.unit_price = self.product_id.standard_price


class TravelManifestLine(models.Model):
    _name = "travel.manifest.line"
    _description = "Travel Manifest Line"

    travel_package_id = fields.Many2one(
        "travel.package",
        string="Travel Package",
        ondelete="cascade",
        required=False,
        index=True,
    )
    sale_order_id = fields.Many2one(
        "sale.order",
        string="Sales Order",
        ondelete="cascade",
        index=True,
    )
    partner_id = fields.Many2one(
        "res.partner",
        string="Jamaah",
        required=True,
        index=True,
    )
    title = fields.Selection(
        [("mr", "Mr."), ("mrs", "Mrs."), ("ms", "Ms.")],
        string="Title",
    )
    passport_name = fields.Char(
        related="partner_id.passport_name",
        string="Nama Passpor",
        readonly=True,
    )
    gender = fields.Selection(
        related="partner_id.gender",
        string="Jenis Kelamin",
        readonly=True,
    )
    no_ktp = fields.Char(
        related="partner_id.no_ktp",
        string="No. KTP",
        readonly=True,
    )
    passport_number = fields.Char(
        related="partner_id.passport_number",
        string="No. Passpor",
        readonly=True,
    )
    birth_date = fields.Date(
        related="partner_id.birth_date",
        string="Tanggal Lahir",
        readonly=True,
    )
    birth_place = fields.Char(
        related="partner_id.birth_place",
        string="Tempat Lahir",
        readonly=True,
    )
    passport_issue_date = fields.Date(
        related="partner_id.passport_issue_date",
        string="Tanggal Berlaku",
        readonly=True,
    )
    passport_expiry = fields.Date(
        related="partner_id.passport_expiry",
        string="Tanggal Expired",
        readonly=True,
    )
    immigration_office = fields.Char(
        related="partner_id.immigration_office",
        string="Imigrasi",
        readonly=True,
    )
    room_type = fields.Selection(
        [("quad", "Quad"), ("triple", "Triple"), ("double", "Double")],
        string="Tipe Kamar",
        default="quad",
    )
    age = fields.Integer(string="Umur", compute="_compute_age")
    mahrom_id = fields.Many2one("res.partner", string="Mahrom")
    agent_id = fields.Many2one("res.partner", string="Agent")
    notes = fields.Char(string="Notes")
    scan_passport = fields.Image(
        related="partner_id.scan_passport",
        string="Scan Passpor",
        readonly=True,
    )
    scan_marriage_book = fields.Image(
        related="partner_id.scan_marriage_book",
        string="Scan Buku Nikah",
        readonly=True,
    )
    scan_ktp = fields.Image(
        related="partner_id.scan_ktp",
        string="Scan KTP",
        readonly=True,
    )
    scan_kk = fields.Image(
        related="partner_id.scan_kk",
        string="Scan Kartu Keluarga",
        readonly=True,
    )

    @api.depends("birth_date")
    def _compute_age(self):
        today = fields.Date.today()
        for rec in self:
            if rec.birth_date:
                rec.age = (
                    today.year
                    - rec.birth_date.year
                    - ((today.month, today.day) < (rec.birth_date.month, rec.birth_date.day))
                )
            else:
                rec.age = 0
