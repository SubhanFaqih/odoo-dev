{
    'name': "Travel Umroh",

    'summary': "Manajemen paket perjalanan, manifest jamaah, dan operasional travel umroh",

    'description': """
Modul Travel Umroh untuk mengelola master data jamaah, hotel, airlines, paket perjalanan,
manifest keberangkatan, sales order, delivery order, dan invoice.
    """,

    'author': "My Company",
    'website': "https://www.yourcompany.com",

    'category': 'Services',
    'version': '0.1',
    'license': 'LGPL-3',

    # any module necessary for this one to work correctly
    'depends': ['base', 'mail', 'product', 'mrp', 'sale', 'stock', 'account'],

    # always loaded
    'data': [
        'security/travel_security.xml',
        'security/ir.access.csv',
        'data/sequence.xml',
        'views/res_partner_views.xml',
        'views/mrp_bom_views.xml',
        'views/product_template_views.xml',
        'views/travel_package_views.xml',
        'views/sale_order_views.xml',
        'views/menu.xml',
        'report/travel_package_report.xml',
        'report/delivery_order_report.xml',
        'report/invoice_report.xml',
    ],
    'application': True,
    'installable': True,
}

