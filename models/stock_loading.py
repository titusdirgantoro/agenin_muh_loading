from odoo import models, fields, api
from odoo.exceptions import ValidationError
class StockLoading(models.Model):
    _name = 'stock.loading'
    _inherit = ['mail.thread']

    name = fields.Char('Number Doc', tracking=True, default="New", copy=False)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirm', 'Confirmed'),
        ('done', 'Done'),
        ('cancel', 'Cancelled'),
    ], string='State', default= "draft", tracking=True)
    distributor_id = fields.Many2one('res.partner', string='Distributor', tracking=True)
    date = fields.Date('Date', tracking=True)
    company_id = fields.Many2one('res.company', string='Company', required=True)
    # hierachy_sales = fields.Selection([
    #     ('GRSM', 'GRSM'),
    #     ('RSM', 'RSM'),
    #     ('SS', 'SS'),
    #     ('SKH', 'SKH'),
    # ], string='Sales Hierarchy')
    location_id = fields.Many2one('stock.location', string='Source Location', tracking=True)
    location_dest_id = fields.Many2one('stock.location', string='Destination Location', tracking=True)
    grsm_id = fields.Many2one('res.users', string='GRSM', tracking=True)
    rsm_id = fields.Many2one('res.users', string='RSM', tracking=True)
    ss_id = fields.Many2one('res.users', string='SS', tracking=True)
    skh_id = fields.Many2one('res.users', string='SKH', tracking=True)

    picking_ids = fields.One2many('stock.picking', 'stock_loading_id', string='Transfers')
    picking_count = fields.Integer(string="Transfers Count", compute="_compute_picking_count")
    line_ids = fields.One2many('stock.loading.line', 'stock_loading_id', string='Lines', copy=True)
    total_qty = fields.Float('Total Quantity', compute="_compute_total_qty", store=True)

    _sql_constraints = [
        ('name_company_uniq',
        'unique(name, company_id)',
        'Number Doc must be unique per company.')
    ]
    
    @api.depends('picking_ids')
    def _compute_picking_count(self):
        for rec in self:
            rec.picking_count = len(rec.picking_ids)

    @api.depends("line_ids.quantity")
    def _compute_total_qty(self):
        for rec in self:
            rec.total_qty = sum([line.quantity for line in rec.line_ids]) if rec.line_ids else 0

    def action_view_pickings(self):
        self.ensure_one()
        action = self.env["ir.actions.act_window"]._for_xml_id(
            "stock.action_picking_tree_all"
        )
        action["domain"] = [("id", "in", self.picking_ids.ids)]
        action["context"] = dict(
            self.env.context,
            default_stock_loading_id=self.id,
        )
        return action

    def action_confirm(self):
        for rec in self:
            rec._action_confirm()

    def _action_confirm(self):
        for rec in self:
            if not rec.name or rec.name == 'New':
                rec.name = self.env['ir.sequence'].with_company(rec.company_id.id).next_by_code('stock.loading') or 'New'

            if not rec.line_ids:
                raise ValidationError("Stock Loading doesn't have a Product Line")
            
            rec.write({
                "state": "confirm"
            })
            
        return True
    
    def action_done(self):
        self._action_done()
    
    def _action_done(self):
        for rec in self:
            # create Internal Transfer
            if rec.picking_ids and not rec.picking_ids.filtered(lambda x : x.state != 'done'):
                rec.state = "done"
                return True
            picking_type_obj = self.env['stock.picking.type']
            picking_obj = self.env['stock.picking']
            picking_type_id = picking_type_obj.search(
                [
                    ('code', '=', 'internal'),
                    ('company_id', '=', rec.company_id.id),
                ], limit = 1
            )
            map_location = {}
            picking_ids = []
            new_picking = picking_obj.browse()
            for line in rec.line_ids:
                if line.location_id not in map_location:
                    map_location[line.location_id] = line
                else:
                    map_location[line.location_id] |= line
            for loc, lines in map_location.items():
                vals = {
                    "origin": rec.name,
                    "company_id": rec.company_id.id,
                    "picking_type_id": picking_type_id.id,
                    "location_id" : loc.id,
                    "location_dest_id": lines[0].location_dest_id.id,
                    "stock_loading_id": rec.id
                }
                picking_id = picking_obj.create(vals)
                vals_line = [
                    (0, 0, {
                        "name": line.product_id.name,
                        "product_id": line.product_id.id,
                        "product_uom": line.uom_id.id,
                        "product_uom_qty": line.quantity,
                        "location_id": line.location_id.id,
                        "location_dest_id": line.location_dest_id.id,
                        "company_id": rec.company_id.id
                    })
                    for line in lines
                ]
                picking_id.move_ids_without_package = vals_line

                picking_id.action_confirm()
                picking_id.action_assign()
                picking_id.button_validate()

                new_picking |= picking_id
            if new_picking:
                rec.picking_ids = [(6, 0, new_picking.ids)]
            
            if new_picking.filtered(lambda x : x.state != 'done'):
                pass
            else:
                rec.state = "done"
        return True

    def action_cancel(self):
        self._action_cancel()
    
    def _action_cancel(self):
        for rec in self:
            if rec.picking_ids.filtered(lambda x : x.state == "done"):
                raise ValidationError("Cannot cancel because there are completed (Done) Internal Transfers.")
            
            rec.picking_ids.action_cancel()
            
            rec.write({
                "state": "cancel"
            })
    
    def action_reset_to_draft(self):
        self._action_reset_to_draft()
    
    def _action_reset_to_draft(self):
        for rec in self:
            rec.write({"state": "draft"})