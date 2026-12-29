{
    'name': 'Báo cáo tài chính B01, B02 (Bánh ngon Tini)',
    'version': '20.0.1.0.1',
    'author': 'Nhóm Bánh ngon Tini',
    'summary': 'Báo cáo tình hình tài chính (B01-DN), Kết quả hoạt động kinh doanh (B02-DN) và dashboard tài chính dùng chung',
    'category': 'Accounting/Accounting',
    'license': 'LGPL-3',
    'depends': ['account', 'board', 'sale', 'stock', 'point_of_sale'],
    'data': [
        'security/ir.access.csv',
        'report/bctc_reports.xml',
        'report/bctc_templates.xml',
        'views/bctc_wizard_views.xml',
        'views/bctc_dashboard.xml',
    ],
    'installable': True,
}
