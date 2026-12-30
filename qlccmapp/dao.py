from qlccmapp.models import NguoiQuanLy, QuyDinh, CanHo
from qlccmapp import app, db
import hashlib
from sqlalchemy import func


def load_quy_dinh():
    return QuyDinh.query.order_by('id').all()


def load_can_ho(kw=None, tinh_trang=None, page=1):
    query = CanHo.query

    if kw:
        query = query.filter(CanHo.id.contains(kw))

    if tinh_trang:
        query = query.filter(CanHo.tinh_trang == tinh_trang)

    page_size = app.config['PAGE_SIZE']
    start = (page - 1) * page_size

    return query.order_by('id').slice(start, start + page_size).all()


def count_can_ho():
    return CanHo.query.count()


def authenticate(ten_dang_nhap, mat_khau):
    mat_khau = str(hashlib.md5(mat_khau.strip().encode('utf-8')).hexdigest())

    return NguoiQuanLy.query.filter(
        NguoiQuanLy.ten_dang_nhap == ten_dang_nhap.strip(),
        NguoiQuanLy.mat_khau == mat_khau
    ).first()


def get_user_by_id(user_id):
    return NguoiQuanLy.query.get(user_id)


def count_can_ho_by_tinh_trang():
    return (db.session.query(CanHo.tinh_trang, func.count(CanHo.id))
            .group_by(CanHo.tinh_trang).all())


if __name__ == '__main__':
    with app.app_context():
        print(count_can_ho_by_tinh_trang())


import hashlib
from qlccmapp import db
from qlccmapp.models import NguoiQuanLy, CanHo, QuyDinh, HopDong


# =========================
# 1. XÁC THỰC ĐĂNG NHẬP
# =========================
def get_user_by_id(user_id):
    return NguoiQuanLy.query.get(user_id)


def auth_user(username, password):
    if username and password:
        password = str(hashlib.md5(password.strip().encode('utf-8')).hexdigest())
        return NguoiQuanLy.query.filter(
            NguoiQuanLy.ten_dang_nhap == username.strip(),
            NguoiQuanLy.mat_khau == password
        ).first()
    return None


# =========================
# 2. QUY ĐỊNH (Dùng cho dropdown chọn quy định khi thêm/sửa căn hộ)
# =========================
def load_quy_dinh():
    return QuyDinh.query.all()


# =========================
# 3. UC01: QUẢN LÝ DANH SÁCH CĂN HỘ
# =========================
def load_can_ho(kw=None):
    query = CanHo.query

    if kw:
        kw = kw.strip()
        # Tìm theo mã căn hộ (A101...) hoặc loại phòng (1PN, 2PN...)
        query = query.filter(
            (CanHo.id.contains(kw)) | (CanHo.loai_phong.contains(kw))
        )

    return query.order_by(CanHo.id.asc()).all()


def get_can_ho_by_id(can_ho_id):
    return CanHo.query.get(can_ho_id)


def add_can_ho(id, dien_tich, loai_phong, tinh_trang='Trống', quy_dinh_id=None):
    # Kiểm tra trùng mã căn hộ
    if CanHo.query.get(id):
        return False, f"Mã căn hộ '{id}' đã tồn tại!"

    ch = CanHo(
        id=id.strip(),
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

    # Kiểm tra căn hộ có hợp đồng đang hiệu lực hay không (theo UC01)
    hop_dong_hieu_luc = HopDong.query.filter_by(
        can_ho_id=can_ho_id,
        trang_thai='Hiệu lực'
    ).first()

    if hop_dong_hieu_luc or ch.tinh_trang == 'Đang thuê':
        return False, "Không thể xóa căn hộ đang có hợp đồng hiệu lực hoặc đang được thuê!"

    db.session.delete(ch)
    db.session.commit()
    return True, "Xóa căn hộ thành công!"