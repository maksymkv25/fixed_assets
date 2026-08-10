{
    'name': 'Видача основних засобів',
    'version': '18.0.1.0.0',
    'category': 'Human Resources/Equipment',
    'summary': 'Видача обладнання співробітникам, історія видачі та друк акта',
    'depends': ['maintenance', 'hr_maintenance'],
    'data': [
        'security/ir.model.access.csv',
        'data/ir_sequence_data.xml',
        'report/fixed_asset_handover_templates.xml',
        'report/fixed_asset_reports.xml',
        'views/fixed_asset_assignment_views.xml',
        'views/maintenance_equipment_views.xml',
        'views/fixed_assets_menus.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
