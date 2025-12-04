from odoo.tests import SavepointCase, tagged


@tagged('post_install', '-at_install')
class TestStockLoading(SavepointCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        cls.company = cls.env.company

        cls.distributor = cls.env['res.partner'].create({
            'name': 'Test Distributor',
            'company_id': cls.company.id,
        })

        cls.product = cls.env['product.product'].create({
            'name': 'Test Product',
            'type': 'product',
            'uom_id': cls.env.ref('uom.product_uom_unit').id,
            'uom_po_id': cls.env.ref('uom.product_uom_unit').id,
            'company_id': cls.company.id,
        })

        cls.location_src = cls.env.ref('stock.stock_location_stock')
        cls.location_dest = cls.env['stock.location'].create({
            'name': 'Loading Destination',
            'usage': 'internal',
            'location_id': cls.location_src.location_id.id,
            'company_id': cls.company.id,
        })

    def test_01_stock_loading_flow(self):
        StockLoading = self.env['stock.loading']

        loading = StockLoading.create({
            'distributor_id': self.distributor.id,
            'company_id': self.company.id,
            'date': '2025-01-01',
            'location_id': self.location_src.id,
            'location_dest_id': self.location_dest.id,
            'line_ids': [(0, 0, {
                'product_id': self.product.id,
                'uom_id': self.product.uom_id.id,
                'quantity': 5.0,
                'location_id': self.location_src.id,
                'location_dest_id': self.location_dest.id,
            })],
        })

        self.assertEqual(loading.state, 'draft')
        self.assertFalse(loading.picking_ids)

        loading.action_confirm()
        self.assertEqual(loading.state, 'confirm')
        self.assertTrue(loading.name, "Name/Number Doc should be set on confirm")

        loading.action_done()
        self.assertEqual(loading.state, 'done')

        self.assertTrue(loading.picking_ids, "Internal Transfer should be created")
        self.assertEqual(len(loading.picking_ids), 1)

        picking = loading.picking_ids[0]
        self.assertEqual(picking.picking_type_id.code, 'internal')
        self.assertEqual(picking.location_id, self.location_src)
        self.assertEqual(picking.location_dest_id, self.location_dest)
        self.assertEqual(len(picking.move_ids_without_package), 1)
        self.assertEqual(picking.move_ids_without_package[0].product_id, self.product)
        self.assertEqual(picking.state, 'done')
