{
    'name': 'Видача основних засобів — Склад',
    'version': '18.0.1.0.0',
    'category': 'Human Resources/Equipment',
    'summary': 'Переміщення ОЗ по складських локаціях при видачі та поверненні',
    'depends': ['fixed_assets', 'stock'],
    'data': [
        'data/fixed_assets_stock_data.xml',
        'views/maintenance_equipment_views.xml',
        'views/fixed_asset_assignment_views.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
