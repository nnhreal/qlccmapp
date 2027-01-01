import hashlib
from idlelib import query

from sqlalchemy import func
from qlccmapp import app, db
from qlccmapp.models import NguoiQuanLy, QuyDinh, CanHo, HopDong, HoaDonTienPhong
from datetime import date


# =========================
# XÁC THỰC ĐĂNG NHẬP
# =========================
def get_user_by_id(user_id):
    return NguoiQuanLy.query.get(user_id)


def authenticate(ten_dang_nhap, mat_khau):
    if ten_dang_nhap and mat_khau:
        mat_khau = str(hashlib.md5(mat_khau.strip().encode('utf-8')).hexdigest())
        return NguoiQuanLy.query.filter(
            NguoiQuanLy.ten_dang_nhap == ten_dang_nhap.strip(),
            NguoiQuanLy.mat_khau == mat_khau
        ).first()
    return None


# =========================
# QUY ĐỊNH & THỐNG KÊ
# =========================
def load_quy_dinh():
    return QuyDinh.query.order_by(QuyDinh.id.asc()).all()


def count_can_ho(kw=None, tinh_trang=None):
    truy_van = CanHo.query
    if kw:
        kw = kw.strip()
        truy_van = truy_van.filter((CanHo.id.contains(kw)) | (CanHo.loai_phong.contains(kw)))

    if tinh_trang:
        truy_van = truy_van.filter(CanHo.tinh_trang == tinh_trang)

    return truy_van.count()


def count_can_ho_by_tinh_trang():
    return (db.session.query(CanHo.tinh_trang, func.count(CanHo.id))
            .group_by(CanHo.tinh_trang).all())


# =========================
# YÊU CẦU 5: THAY ĐỔI QUY ĐỊNH
# =========================
def get_quy_dinh_hien_hanh():
    return QuyDinh.query.order_by(QuyDinh.id.desc()).first()


def add_quy_dinh(gia_dien, gia_nuoc, phi_dv, so_nguoi_toi_da, nguoi_quan_ly_id):
    if gia_dien < 0 or gia_nuoc < 0 or phi_dv < 0 or so_nguoi_toi_da <= 0:
        return False, "Các giá trị quy định không hợp lệ!"

    qd = QuyDinh(
        gia_dien=gia_dien,
        gia_nuoc=gia_nuoc,
        phi_dv=phi_dv,
        so_nguoi_toi_da=so_nguoi_toi_da,
        nguoi_quan_ly_id=nguoi_quan_ly_id
    )
    db.session.add(qd)
    db.session.commit()
    return True, "Cập nhật quy định mới thành công!"


# =========================
# UC01: QUẢN LÝ DANH SÁCH CĂN HỘ
# =========================
def load_can_ho(kw=None, tinh_trang=None, page=1):
    query = CanHo.query

    if kw:
        kw = kw.strip()
        # Tìm theo mã căn hộ (A101...) hoặc loại phòng (1PN, 2PN...)
        query = query.filter(
            (CanHo.id.contains(kw)) | (CanHo.loai_phong.contains(kw))
        )

    if tinh_trang:
        query = query.filter(CanHo.tinh_trang == tinh_trang)

    page_size = app.config['PAGE_SIZE']
    start = (page - 1) * page_size

    return query.order_by(CanHo.id.asc()).slice(start, start + page_size).all()


def get_can_ho_by_id(can_ho_id):
    return CanHo.query.get(can_ho_id)


def add_can_ho(id, dien_tich, loai_phong, tinh_trang='Trống', quy_dinh_id=None):
    id = id.strip()
    if CanHo.query.get(id):
        return False, f"Mã căn hộ '{id}' đã tồn tại!"

    ch = CanHo(
        id=id,
        dien_tich=dien_tich,
        loai_phong=loai_phong,
        tinh_trang=tinh_trang,
        quy_dinh_id=quy_dinh_id
    )
    db.session.add(ch)
    db.session.commit()
    return True, "Thêm căn hộ thành công!"


def update_can_ho(can_ho_id, dien_tich, loai_phong, tinh_trang, quy_dinh_id=None):
    ch = CanHo.query.get(can_ho_id)
    if not ch:
        return False, "Không tìm thấy căn hộ!"

    ch.dien_tich = dien_tich
    ch.loai_phong = loai_phong
    ch.tinh_trang = tinh_trang
    ch.quy_dinh_id = quy_dinh_id

    db.session.commit()
    return True, "Cập nhật căn hộ thành công!"


def delete_can_ho(can_ho_id):
    ch = CanHo.query.get(can_ho_id)
    if not ch:
        return False, "Không tìm thấy căn hộ!"

    hop_dong_hieu_luc = HopDong.query.filter_by(
        can_ho_id=can_ho_id,
        trang_thai='Hiệu lực'
    ).first()

    if hop_dong_hieu_luc or ch.tinh_trang == 'Đang thuê':
        return False, "Không thể xóa căn hộ đang có hợp đồng hiệu lực hoặc đang được thuê!"

    db.session.delete(ch)
    db.session.commit()
    return True, "Xóa căn hộ thành công!"


# =========================
# UC03: LẬP HÓA ĐƠN THU TIỀN
# =========================
def load_hop_dong_hieu_luc():
    return HopDong.query.filter(
        HopDong.trang_thai.in_(['Hiệu lực', 'Đang hiệu lực'])
    ).order_by(HopDong.can_ho_id.asc()).all()


def get_chi_so_cu_gan_nhat(hop_dong_id):
    hd_truoc = (HoaDonTienPhong.query
                .filter_by(hop_dong_id=hop_dong_id)
                .order_by(HoaDonTienPhong.thang.desc(), HoaDonTienPhong.id.desc())
                .first())
    if hd_truoc:
        return hd_truoc.chi_so_dien_moi or 0, hd_truoc.chi_so_nuoc_moi or 0
    return 0, 0


def load_hoa_don():
    return (HoaDonTienPhong.query
            .order_by(HoaDonTienPhong.thang.desc(), HoaDonTienPhong.id.desc())
            .all())


def add_hoa_don(hop_dong_id, nam, thang, chi_so_dien_moi, chi_so_nuoc_moi, nguoi_quan_ly_id):
    hd = HopDong.query.get(hop_dong_id)
    if not hd:
        return False, "Không tìm thấy hợp đồng!"

    # Lấy ngày đầu tháng làm mốc (ví dụ: 2026-12-01)
    ngay_thang = date(nam, thang, 1)

    # Chống lập trùng hóa đơn trong cùng một tháng cho hợp đồng này
    da_ton_tai = HoaDonTienPhong.query.filter_by(
        hop_dong_id=hop_dong_id,
        thang=ngay_thang
    ).first()
    if da_ton_tai:
        return False, f"Hóa đơn tháng {thang:02d}/{nam} cho phòng {hd.can_ho_id} đã được lập!"

    # Lấy quy định hiện hành mới nhất
    qd = get_quy_dinh_hien_hanh()
    if not qd:
        return False, "Chưa có quy định đơn giá! Vui lòng cập nhật ở mục Quy định."

    # Lấy chỉ số cũ từ hóa đơn tháng trước
    dien_cu, nuoc_cu = get_chi_so_cu_gan_nhat(hop_dong_id)

    if chi_so_dien_moi < dien_cu:
        return False, f"Chỉ số điện mới ({chi_so_dien_moi}) không được nhỏ hơn chỉ số cũ ({dien_cu})!"
    if chi_so_nuoc_moi < nuoc_cu:
        return False, f"Chỉ số nước mới ({chi_so_nuoc_moi}) không được nhỏ hơn chỉ số cũ ({nuoc_cu})!"

    # Tính tiền
    tien_phong = float(hd.gia_thue)
    tien_dien = (chi_so_dien_moi - dien_cu) * float(qd.gia_dien)
    tien_nuoc = (chi_so_nuoc_moi - nuoc_cu) * float(qd.gia_nuoc)
    # Phí dịch vụ tính theo đầu người
    phi_dv = float(qd.phi_dv) * int(hd.so_nguoi_o)
    tong_cong = tien_phong + tien_dien + tien_nuoc + phi_dv

    hoa_don = HoaDonTienPhong(
        thang=ngay_thang,
        tien_phong=tien_phong,
        chi_so_dien_cu=dien_cu,
        chi_so_dien_moi=chi_so_dien_moi,
        chi_so_nuoc_cu=nuoc_cu,
        chi_so_nuoc_moi=chi_so_nuoc_moi,
        tien_dien=tien_dien,
        tien_nuoc=tien_nuoc,
        phi_dv=phi_dv,
        tong_cong=tong_cong,
        trang_thai_thanh_toan=False,
        hop_dong_id=hd.id,
        quy_dinh_id=qd.id,
        nguoi_quan_ly_id=nguoi_quan_ly_id
    )
    db.session.add(hoa_don)
    db.session.commit()
    return True, f"Lập hóa đơn phòng {hd.can_ho_id} tháng {thang:02d}/{nam} thành công! Tổng cộng: {tong_cong:,.0f}đ"


def thanh_toan_hoa_don(hoa_don_id):
    hoa_don = HoaDonTienPhong.query.get(hoa_don_id)
    if not hoa_don:
        return False, "Không tìm thấy hóa đơn!"

    hoa_don.trang_thai_thanh_toan = True
    db.session.commit()
    return True, "Đã xác nhận thanh toán hóa đơn!"


if __name__ == '__main__':
    with app.app_context():
        print(count_can_ho_by_tinh_trang())