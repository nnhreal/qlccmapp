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