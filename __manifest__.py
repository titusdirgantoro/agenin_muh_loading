{
    'name': 'Stock Loading',
    'version': '18.0.1.0.1',
    'category': 'Inventory',
    'description': """
    """,
    'depends': ['stock'],
    'data': [
        'data/data.xml',
        'security/security.xml',
        'security/ir.model.access.csv',
        'views/stock_loading_views.xml',
        'views/menuitem_views.xml',
    ],
    'test': [
        'tests/stock_loading_tests.py',
    ],
}
