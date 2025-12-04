from odoo import models, fields, api

class StockPicking(models.Model):
    _inherit = 'stock.picking'

    stock_loading_id = fields.Many2one('stock.loading', string='Stock Loading')
