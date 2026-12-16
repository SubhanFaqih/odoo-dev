from odoo import api, Command, fields, models
from odoo.exceptions import UserError


class SaleOrder(models.Model):
    _inherit = "sale.order"

    travel_package_id = fields.Many2one(
        "travel.package",
        string="Paket Perjalanan",
        domain="[('state', '=', 'confirm')]",
        index=True,
    )
    manifest_line_ids = fields.One2many(
        "travel.manifest.line",
        "sale_order_id",
        string="Manifest",
    )

    @api.onchange("travel_package_id")
    def _onchange_travel_package_id(self):
        if not self.travel_package_id:
            self.order_line = [Command.clear()]
            return
        qty = float(len(self.manifest_line_ids)) or 1.0
        lines = []
        if self.travel_package_id.product_id:
            lines.append(
                Command.create({
                    "product_id": self.travel_package_id.product_id.id,
                    "product_uom_qty": qty,
                })
            )
        if self.travel_package_id.package_id:
            lines.append(
                Command.create({
                    "product_id": self.travel_package_id.package_id.id,
                    "product_uom_qty": qty,
                    "price_unit": 0.0,
                })
            )
        self.order_line = [Command.clear()] + lines

    @api.onchange("manifest_line_ids")
    def _onchange_manifest_line_ids(self):
        if not self.travel_package_id:
            return
        qty = float(len(self.manifest_line_ids)) or 1.0
        package_products = {
            self.travel_package_id.product_id.id,
            self.travel_package_id.package_id.id,
        }
        package_products.discard(False)
        for line in self.order_line:
            if line.product_id.id in package_products:
                line.product_uom_qty = qty

    def action_confirm(self):
        for order in self:
            if order.travel_package_id:
                if not order.manifest_line_ids:
                    raise UserError(
                        self.env._("Manifest jamaah harus diisi minimal 1 orang sebelum mengonfirmasi Sales Order.")
                    )
                if len(order.manifest_line_ids) > order.travel_package_id.remaining_quota:
                    raise UserError(
                        self.env._(
                            "Kuota Travel Package '%s' tidak mencukupi (sisa: %s, jamaah: %s).",
                            order.travel_package_id.display_name,
                            order.travel_package_id.remaining_quota,
                            len(order.manifest_line_ids),
                        )
                    )
                seen_partners = set()
                existing_partners = set(order.travel_package_id.manifest_line_ids.mapped("partner_id").ids)
                for manifest in order.manifest_line_ids:
                    if manifest.partner_id.id in seen_partners or manifest.partner_id.id in existing_partners:
                        raise UserError(
                            self.env._(
                                "Jamaah '%s' sudah terdaftar pada Travel Package '%s'.",
                                manifest.partner_id.display_name,
                                order.travel_package_id.display_name,
                            )
                        )
                    seen_partners.add(manifest.partner_id.id)
        res = super().action_confirm()
        for order in self:
            if order.travel_package_id and order.manifest_line_ids:
                for manifest in order.manifest_line_ids:
                    vals = {"travel_package_id": order.travel_package_id.id}
                    if not manifest.agent_id and order.partner_id:
                        vals["agent_id"] = order.partner_id.id
                    manifest.write(vals)
        return res

    def _action_cancel(self):
        res = super()._action_cancel()
        self.mapped("manifest_line_ids").write({"travel_package_id": False})
        return res
