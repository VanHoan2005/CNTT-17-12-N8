from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import date
import calendar


class BangLuong(models.Model):
    _name = 'bang_luong'
    _description = 'Bảng lương tháng'
    _rec_name = 'ten_bang_luong'
    _order = 'nam desc, thang desc, nhan_vien_id asc'

    # -------------------------------------------------------------------------
    # Thông tin cơ bản
    # -------------------------------------------------------------------------
    nhan_vien_id = fields.Many2one('nhan_vien', string="Nhân viên", required=True)
    thang = fields.Selection(
        [(str(i), f'Tháng {i}') for i in range(1, 13)],
        string="Tháng", required=True
    )
    nam = fields.Char("Năm", required=True)

    ten_bang_luong = fields.Char(
        "Tên bảng lương",
        compute='_compute_ten_bang_luong',
        store=True
    )

    @api.depends('nhan_vien_id', 'thang', 'nam')
    def _compute_ten_bang_luong(self):
        for record in self:
            if record.nhan_vien_id and record.thang and record.nam:
                record.ten_bang_luong = (
                    f"{record.nhan_vien_id.ho_va_ten} - "
                    f"Tháng {record.thang}/{record.nam}"
                )
            else:
                record.ten_bang_luong = ""

    # -------------------------------------------------------------------------
    # Dữ liệu chấm công (tổng hợp từ bang_cham_cong)
    # -------------------------------------------------------------------------
    so_ngay_di_lam = fields.Integer(
        "Số ngày đi làm",
        compute='_compute_du_lieu_cham_cong',
        store=True
    )
    so_ngay_vang_mat = fields.Integer(
        "Số ngày vắng mặt (không phép)",
        compute='_compute_du_lieu_cham_cong',
        store=True
    )
    so_ngay_vang_co_phep = fields.Integer(
        "Số ngày vắng có phép",
        compute='_compute_du_lieu_cham_cong',
        store=True
    )
    tong_phut_di_muon = fields.Float(
        "Tổng phút đi muộn",
        compute='_compute_du_lieu_cham_cong',
        store=True
    )
    tong_phut_ve_som = fields.Float(
        "Tổng phút về sớm",
        compute='_compute_du_lieu_cham_cong',
        store=True
    )

    @api.depends('nhan_vien_id', 'thang', 'nam')
    def _compute_du_lieu_cham_cong(self):
        for record in self:
            if not (record.nhan_vien_id and record.thang and record.nam):
                record.so_ngay_di_lam = 0
                record.so_ngay_vang_mat = 0
                record.so_ngay_vang_co_phep = 0
                record.tong_phut_di_muon = 0.0
                record.tong_phut_ve_som = 0.0
                continue

            thang = int(record.thang)
            nam = int(record.nam)
            ngay_dau = date(nam, thang, 1)
            ngay_cuoi = date(nam, thang, calendar.monthrange(nam, thang)[1])

            cham_congs = self.env['bang_cham_cong'].search([
                ('nhan_vien_id', '=', record.nhan_vien_id.id),
                ('ngay_cham_cong', '>=', ngay_dau),
                ('ngay_cham_cong', '<=', ngay_cuoi),
            ])

            di_lam = len(cham_congs.filtered(
                lambda c: c.trang_thai in ('di_lam', 'di_muon', 've_som', 'di_muon_ve_som')
            ))
            vang_mat = len(cham_congs.filtered(lambda c: c.trang_thai == 'vang_mat'))
            vang_co_phep = len(cham_congs.filtered(lambda c: c.trang_thai == 'vang_mat_co_phep'))
            phut_di_muon = sum(cham_congs.mapped('phut_di_muon'))
            phut_ve_som = sum(cham_congs.mapped('phut_ve_som'))

            record.so_ngay_di_lam = di_lam
            record.so_ngay_vang_mat = vang_mat
            record.so_ngay_vang_co_phep = vang_co_phep
            record.tong_phut_di_muon = phut_di_muon
            record.tong_phut_ve_som = phut_ve_som

    # -------------------------------------------------------------------------
    # Cấu hình lương áp dụng
    # -------------------------------------------------------------------------
    cau_hinh_luong_id = fields.Many2one(
        'cau_hinh_luong',
        string="Cấu hình lương",
        compute='_compute_cau_hinh_luong',
        store=True
    )

    @api.depends('nhan_vien_id', 'thang', 'nam')
    def _compute_cau_hinh_luong(self):
        for record in self:
            if record.nhan_vien_id and record.thang and record.nam:
                cau_hinh = self.env['cau_hinh_luong'].get_cau_hinh_tai_thang(
                    record.nhan_vien_id.id,
                    int(record.thang),
                    int(record.nam)
                )
                record.cau_hinh_luong_id = cau_hinh.id if cau_hinh else False
            else:
                record.cau_hinh_luong_id = False

    # -------------------------------------------------------------------------
    # Các thành phần lương
    # -------------------------------------------------------------------------
    luong_co_ban = fields.Float(
        "Lương cơ bản",
        compute='_compute_luong_tu_cau_hinh',
        store=True
    )
    phu_cap = fields.Float(
        "Phụ cấp",
        compute='_compute_luong_tu_cau_hinh',
        store=True
    )
    he_so_khau_tru_di_muon = fields.Float(
        "Hệ số khấu trừ đi muộn (VNĐ/phút)",
        compute='_compute_luong_tu_cau_hinh',
        store=True
    )
    he_so_khau_tru_ve_som = fields.Float(
        "Hệ số khấu trừ về sớm (VNĐ/phút)",
        compute='_compute_luong_tu_cau_hinh',
        store=True
    )

    @api.depends('cau_hinh_luong_id')
    def _compute_luong_tu_cau_hinh(self):
        for record in self:
            if record.cau_hinh_luong_id:
                record.luong_co_ban = record.cau_hinh_luong_id.luong_co_ban
                record.phu_cap = record.cau_hinh_luong_id.phu_cap
                record.he_so_khau_tru_di_muon = record.cau_hinh_luong_id.he_so_khau_tru_di_muon
                record.he_so_khau_tru_ve_som = record.cau_hinh_luong_id.he_so_khau_tru_ve_som
            else:
                record.luong_co_ban = 0.0
                record.phu_cap = 0.0
                record.he_so_khau_tru_di_muon = 0.0
                record.he_so_khau_tru_ve_som = 0.0

    thuong = fields.Float("Thưởng", default=0.0)

    # -------------------------------------------------------------------------
    # Tính toán khấu trừ & tổng lương
    # -------------------------------------------------------------------------
    tien_khau_tru_di_muon = fields.Float(
        "Tiền khấu trừ đi muộn",
        compute='_compute_khau_tru',
        store=True
    )
    tien_khau_tru_ve_som = fields.Float(
        "Tiền khấu trừ về sớm",
        compute='_compute_khau_tru',
        store=True
    )
    tong_khau_tru = fields.Float(
        "Tổng khấu trừ",
        compute='_compute_khau_tru',
        store=True
    )

    @api.depends(
        'tong_phut_di_muon', 'tong_phut_ve_som',
        'he_so_khau_tru_di_muon', 'he_so_khau_tru_ve_som'
    )
    def _compute_khau_tru(self):
        for record in self:
            record.tien_khau_tru_di_muon = record.tong_phut_di_muon * record.he_so_khau_tru_di_muon
            record.tien_khau_tru_ve_som = record.tong_phut_ve_som * record.he_so_khau_tru_ve_som
            record.tong_khau_tru = record.tien_khau_tru_di_muon + record.tien_khau_tru_ve_som

    tong_luong = fields.Float(
        "Tổng lương thực nhận",
        compute='_compute_tong_luong',
        store=True
    )

    @api.depends('luong_co_ban', 'phu_cap', 'thuong', 'tong_khau_tru')
    def _compute_tong_luong(self):
        for record in self:
            record.tong_luong = max(
                0.0,
                record.luong_co_ban + record.phu_cap + record.thuong - record.tong_khau_tru
            )

    # -------------------------------------------------------------------------
    # Trạng thái phê duyệt
    # -------------------------------------------------------------------------
    trang_thai = fields.Selection([
        ('nhap', 'Nháp'),
        ('cho_duyet', 'Chờ duyệt'),
        ('da_duyet', 'Đã duyệt'),
        ('da_thanh_toan', 'Đã thanh toán'),
    ], string="Trạng thái", default='nhap', required=True)

    ghi_chu = fields.Text("Ghi chú")

    # -------------------------------------------------------------------------
    # Hành động chuyển trạng thái
    # -------------------------------------------------------------------------
    def action_gui_duyet(self):
        for record in self:
            if record.trang_thai == 'nhap':
                record.trang_thai = 'cho_duyet'

    def action_duyet(self):
        for record in self:
            if record.trang_thai == 'cho_duyet':
                record.trang_thai = 'da_duyet'

    def action_thanh_toan(self):
        for record in self:
            if record.trang_thai == 'da_duyet':
                record.trang_thai = 'da_thanh_toan'

    def action_huy_duyet(self):
        for record in self:
            if record.trang_thai in ('cho_duyet', 'da_duyet'):
                record.trang_thai = 'nhap'

    def action_lam_moi_du_lieu(self):
        """Tính lại dữ liệu chấm công cho bảng lương này."""
        for record in self:
            record._compute_du_lieu_cham_cong()
            record._compute_cau_hinh_luong()
            record._compute_luong_tu_cau_hinh()
            record._compute_khau_tru()
            record._compute_tong_luong()

    # -------------------------------------------------------------------------
    # Ràng buộc
    # -------------------------------------------------------------------------
    _sql_constraints = [
        (
            'unique_nhan_vien_thang_nam',
            'UNIQUE(nhan_vien_id, thang, nam)',
            'Nhân viên này đã có bảng lương cho tháng/năm này rồi!'
        )
    ]

    @api.constrains('thuong')
    def _check_thuong(self):
        for record in self:
            if record.thuong < 0:
                raise ValidationError("Thưởng không được âm!")
