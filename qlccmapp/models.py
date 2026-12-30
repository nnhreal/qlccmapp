from sqlalchemy import Column, Integer, String, Date, ForeignKey, Numeric, Boolean
from sqlalchemy.orm import relationship
from qlccmapp import db, app
from flask_login import UserMixin
from datetime import date

class BaseModel(db.Model):
    __abstract__ = True

    id = Column(Integer, primary_key=True, autoincrement=True)

class NguoiQuanLy(BaseModel, UserMixin):
    __tablename__ = 'nguoi_quan_ly'
    ten_dang_nhap = Column(String(50), unique=True)
    mat_khau = Column(String(255), nullable=False)
    quy_dinhs = relationship('QuyDinh', backref='nguoi_quan_ly', lazy=True)
    hop_dongs = relationship('HopDong', backref='nguoi_quan_ly', lazy=True)
    hoa_don_tien_phongs = relationship('HoaDonTienPhong', backref='nguoi_quan_ly', lazy=True)

    def __str__(self):
        return self.ten_dang_nhap

class QuyDinh(BaseModel):
    __tablename__ = 'quy_dinh'
    gia_dien = Column(Numeric(12, 0), nullable=False)
    gia_nuoc = Column(Numeric(12, 0), nullable=False)
    phi_dv = Column(Numeric(12, 0), nullable=False)
    so_nguoi_toi_da = Column(Integer, nullable=False)
    nguoi_quan_ly_id = Column(Integer, ForeignKey(NguoiQuanLy.id), nullable=False)
    can_hos = relationship('CanHo', backref='quy_dinh', lazy=True)
    hoa_don_tien_phongs = relationship('HoaDonTienPhong', backref='quy_dinh', lazy=True)

class CanHo(db.Model):
    __tablename__ = 'can_ho'
    id = Column(String(20), primary_key=True)
    dien_tich = Column(Integer)
    loai_phong = Column(String(50))
    tinh_trang = Column(String(20))
    quy_dinh_id = Column(Integer, ForeignKey(QuyDinh.id), nullable=False)
    hop_dongs = relationship('HopDong', backref='can_ho', lazy=True)

    def __str__(self):
        return self.id

class NguoiThue(BaseModel):
    __tablename__ = 'nguoi_thue'
    ho_nguoi_thue = Column(String(50))
    ten_nguoi_thue = Column(String(30))
    ngay_sinh = Column(Date)
    sdt = Column(String(15))
    cccd = Column(String(15), unique=True)
    dia_chi = Column(String(255))
    hop_dongs = relationship('HopDong', backref='nguoi_thue', lazy=True)

    def __str__(self):
        return self.ten_nguoi_thue

class HopDong(BaseModel):
    __tablename__ = 'hop_dong'
    ngay_bat_dau = Column(Date)
    thoi_han = Column(Integer)
    gia_thue = Column(Numeric(12, 0))
    tien_coc = Column(Numeric(12, 0))
    so_nguoi_o = Column(Integer)
    ngay_het_han = Column(Date)
    trang_thai = Column(String(50))
    nguoi_thue_id = Column(Integer, ForeignKey(NguoiThue.id), nullable=False)
    nguoi_quan_ly_id = Column(Integer, ForeignKey(NguoiQuanLy.id), nullable=False)
    can_ho_id = Column(String(20), ForeignKey(CanHo.id), nullable=False)

class HoaDonTienPhong(BaseModel):
    __tablename__ = 'hoa_don_tien_phong'
    thang = Column(Date)
    tien_phong = Column(Numeric(12, 0))
    chi_so_dien_cu = Column(Integer)
    chi_so_dien_moi = Column(Integer)
    chi_so_nuoc_cu = Column(Integer)
    chi_so_nuoc_moi = Column(Integer)
    tien_dien = Column(Numeric(12, 0))
    tien_nuoc = Column(Numeric(12, 0))
    phi_dv = Column(Numeric(12, 0))
    tong_cong = Column(Numeric(12, 0))
    trang_thai_thanh_toan = Column(Boolean)
    hop_dong_id = Column(Integer, ForeignKey(HopDong.id), nullable=False)
    quy_dinh_id = Column(Integer, ForeignKey(QuyDinh.id), nullable=False)
    nguoi_quan_ly_id = Column(Integer, ForeignKey(NguoiQuanLy.id), nullable=False)

# if __name__ == '__main__':
#     with app.app_context():
#         db.create_all()
#
#         import hashlib
#
#         nql = NguoiQuanLy(ten_dang_nhap='admin',
#                           mat_khau=str(hashlib.md5('123456'.encode('utf-8')).hexdigest()))
#         db.session.add(nql)
#         db.session.commit()
#
#         qd = QuyDinh(gia_dien=3500,
#                      gia_nuoc=30000,
#                      phi_dv=200000,
#                      so_nguoi_toi_da=4,
#                      nguoi_quan_ly_id=nql.id)
#         db.session.add(qd)
#         db.session.commit()
#
#         can_hos = [{
#             "id": "A101",
#             "dien_tich": 20,
#             "loai_phong": "2PN",
#             "tinh_trang": "trong",
#             "quy_dinh_id": qd.id
#         }, {
#             "id": "A102",
#             "dien_tich": 25,
#             "loai_phong": "3PN",
#             "tinh_trang": "trong",
#             "quy_dinh_id": qd.id
#         }, {
#             "id": "A103",
#             "dien_tich": 30,
#             "loai_phong": "3PN",
#             "tinh_trang": "trong",
#             "quy_dinh_id": qd.id
#         }]
#
#         for x in can_hos:
#             c = CanHo(id=x['id'],
#                         dien_tich=x['dien_tich'],
#                         loai_phong=x['loai_phong'],
#                         tinh_trang=x['tinh_trang'],
#                         quy_dinh_id=x['quy_dinh_id'])
#             db.session.add(c)
#
#         db.session.commit()
