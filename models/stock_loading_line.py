from odoo import models, fields, api

class StockLoadingLine(models.Model):
    _name = 'stock.loading.line'

    stock_loading_id = fields.Many2one('stock.loading', string='Stock Loading')
    product_id = fields.Many2one('product.product', string='Product', required=True)
    product_uom_category_id = fields.Many2one(related='product_id.uom_id.category_id')
    uom_id = fields.Many2one('uom.uom', string='UoM', domain="[('category_id', '=', product_uom_category_id)]", compute="_compute_product_uom", required=True, store=True, readonly=False, precompute=True,)
    quantity = fields.Float('Quantity')
    location_id = fields.Many2one('stock.location', string='Source Location', required=True)
    location_dest_id = fields.Many2one('stock.location', string='Destination Location', required=True)

    @api.depends('product_id')
    def _compute_product_uom(self):
        for line in self:
            line.uom_id = line.product_id.uom_id.id