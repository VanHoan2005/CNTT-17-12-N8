from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import date


class CauHinhLuong(models.Model):
    _name = 'cau_hinh_luong'
    _description = 'Cấu hình lương nhân viên'
    _rec_name = 'nhan_vien_id'
    _order = 'nhan_vien_id asc, ngay_ap_dung desc'

    nhan_vien_id = fields.Many2one('nhan_vien', string="Nhân viên", required=True)
    ngay_ap_dung = fields.Date("Ngày áp dụng", required=True, default=fields.Date.today)

    luong_co_ban = fields.Float("Lương cơ bản (VNĐ/tháng)", required=True, default=0.0)
    phu_cap = fields.Float("Phụ cấp (VNĐ/tháng)", default=0.0)

    # Hệ số khấu trừ vi phạm
    he_so_khau_tru_di_muon = fields.Float(
        "Khấu trừ mỗi phút đi muộn (VNĐ)",
        default=5000.0,
        help="Số tiền bị khấu trừ cho mỗi phút đi muộn"
    )
    he_so_khau_tru_ve_som = fields.Float(
        "Khấu trừ mỗi phút về sớm (VNĐ)",
        default=5000.0,
        help="Số tiền bị khấu trừ cho mỗi phút về sớm"
    )

    ghi_chu = fields.Text("Ghi chú")

    @api.constrains('luong_co_ban')
    def _check_luong_co_ban(self):
        for record in self:
            if record.luong_co_ban < 0:
                raise ValidationError("Lương cơ bản không được âm!")

    @api.constrains('phu_cap')
    def _check_phu_cap(self):
        for record in self:
            if record.phu_cap < 0:
                raise ValidationError("Phụ cấp không được âm!")

    def get_cau_hinh_tai_thang(self, nhan_vien_id, thang, nam):
        """Lấy cấu hình lương có hiệu lực tại tháng/năm cho nhân viên."""
        ngay_cuoi_thang = date(nam, thang, 1)
        return self.search([
            ('nhan_vien_id', '=', nhan_vien_id),
            ('ngay_ap_dung', '<=', ngay_cuoi_thang),
        ], order='ngay_ap_dung desc', limit=1)
