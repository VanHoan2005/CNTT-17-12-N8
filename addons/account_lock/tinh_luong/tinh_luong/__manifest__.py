# -*- coding: utf-8 -*-
{
    'name': "tinh_luong",

    'summary': "Module tính lương nhân viên theo tháng",

    'description': """
        Module tính lương tháng cho nhân viên dựa trên dữ liệu chấm công.
        Các tính năng:
        - Cấu hình mức lương cơ bản, phụ cấp và hệ số khấu trừ cho từng nhân viên
        - Tự động tổng hợp dữ liệu chấm công (ngày đi làm, phút đi muộn/về sớm)
        - Tính lương: Lương cơ bản + Phụ cấp + Thưởng - Khấu trừ vi phạm
        - Quy trình duyệt lương: Nháp → Chờ duyệt → Đã duyệt → Đã thanh toán
    """,

    'author': "My Company",
    'website': "http://www.yourcompany.com",

    'category': 'Uncategorized',
    'version': '0.1',

    'depends': [
        'base',
        'nhan_su',
        'cham_cong',
    ],

    'data': [
        'security/ir.model.access.csv',
        'views/cau_hinh_luong.xml',
        'views/bang_luong.xml',
        'views/menu.xml',
    ],

    'demo': [],
}
