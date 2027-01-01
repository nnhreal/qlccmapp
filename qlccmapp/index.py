import math
from flask import render_template, request, redirect, flash
from qlccmapp import app, dao, login
from flask_login import login_user, logout_user, login_required, current_user


# =========================
# UC01: QUẢN LÝ DANH SÁCH CĂN HỘ
# =========================
@app.route('/')
@login_required
def index():
    kw = request.args.get('kw')
    tinh_trang = request.args.get('tinh_trang')
    page = request.args.get('page', 1, type=int)

    can_hos = dao.load_can_ho(kw=kw, tinh_trang=tinh_trang, page=page)
    page_size = app.config['PAGE_SIZE']

    return render_template(
        'index.html',
        can_hos=can_hos,
        pages=math.ceil(dao.count_can_ho(kw=kw, tinh_trang=tinh_trang) / page_size),
        current_page=page,
        kw=kw,
        tinh_trang=tinh_trang
    )


@app.route('/can-ho/add', methods=['POST'])
@login_required
def add_can_ho_view():
    id = request.form.get('id')
    dien_tich = request.form.get('dien_tich', type=int)
    loai_phong = request.form.get('loai_phong')
    tinh_trang = request.form.get('tinh_trang', 'Trống')
    quy_dinh_id = request.form.get('quy_dinh_id', type=int)

    ok, msg = dao.add_can_ho(id, dien_tich, loai_phong, tinh_trang, quy_dinh_id)
    flash(msg, 'success' if ok else 'danger')
    return redirect('/')


@app.route('/can-ho/update/<can_ho_id>', methods=['POST'])
@login_required
def update_can_ho_view(can_ho_id):
    dien_tich = request.form.get('dien_tich', type=int)
    loai_phong = request.form.get('loai_phong')
    tinh_trang = request.form.get('tinh_trang')
    quy_dinh_id = request.form.get('quy_dinh_id', type=int)

    ok, msg = dao.update_can_ho(can_ho_id, dien_tich, loai_phong, tinh_trang, quy_dinh_id)
    flash(msg, 'success' if ok else 'danger')
    return redirect('/')


@app.route('/can-ho/delete/<can_ho_id>', methods=['POST'])
@login_required
def delete_can_ho_view(can_ho_id):
    ok, msg = dao.delete_can_ho(can_ho_id)
    flash(msg, 'success' if ok else 'danger')
    return redirect('/')


# =========================
# UC02: LẬP HỢP ĐỒNG (Bạn cùng nhóm)
# =========================


# =========================
# UC03: LẬP HÓA ĐƠN THU TIỀN (Phần của bạn)
# =========================


# =========================
# UC04: BÁO CÁO DOANH THU (Bạn cùng nhóm)
# =========================


# =========================
# ĐĂNG NHẬP / ĐĂNG XUẤT
# =========================
@app.route('/login')
def login_view():
    return render_template('login.html')


@app.route('/login', methods=['post'])
def login_process():
    ten_dang_nhap = request.form.get('ten_dang_nhap')
    mat_khau = request.form.get('mat_khau')

    user = dao.authenticate(ten_dang_nhap, mat_khau)
    if user:
        login_user(user=user)
        next_page = request.args.get('next')
        if next_page:
            return redirect(next_page)
        return redirect('/')
    else:
        flash('Thông tin đăng nhập không hợp lệ! Vui lòng kiểm tra lại', 'danger')
        return redirect('/login')


@app.route('/logout')
def logout_process():
    logout_user()
    return redirect('/login')


@app.context_processor
def common_responses():
    return {
        'quy_dinh': dao.load_quy_dinh()
    }


@login.user_loader
def load_user(user_id):
    return dao.get_user_by_id(user_id)


# =========================
# YÊU CẦU 5: THAY ĐỔI QUY ĐỊNH
# =========================
@app.route('/quy-dinh', methods=['GET', 'POST'])
@login_required
def quy_dinh_view():
    if request.method == 'POST':
        gia_dien = request.form.get('gia_dien', type=float)
        gia_nuoc = request.form.get('gia_nuoc', type=float)
        phi_dv = request.form.get('phi_dv', type=float)
        so_nguoi_toi_da = request.form.get('so_nguoi_toi_da', type=int)

        ok, msg = dao.add_quy_dinh(
            gia_dien=gia_dien,
            gia_nuoc=gia_nuoc,
            phi_dv=phi_dv,
            so_nguoi_toi_da=so_nguoi_toi_da,
            nguoi_quan_ly_id=current_user.id
        )
        flash(msg, 'success' if ok else 'danger')
        return redirect('/quy-dinh')

    qd_hien_hanh = dao.get_quy_dinh_hien_hanh()
    lich_su_qd = dao.QuyDinh.query.order_by(dao.QuyDinh.id.desc()).all()

    return render_template(
        'quy_dinh.html',
        qd_hien_hanh=qd_hien_hanh,
        lich_su_qd=lich_su_qd
    )


@app.route('/quy-dinh/ap-dung-lai/<int:qd_id>', methods=['POST'])
@login_required
def ap_dung_lai_quy_dinh(qd_id):
    qd_cu = dao.QuyDinh.query.get(qd_id)
    if not qd_cu:
        flash("Không tìm thấy quy định!", "danger")
        return redirect('/quy-dinh')

    ok, msg = dao.add_quy_dinh(
        gia_dien=qd_cu.gia_dien,
        gia_nuoc=qd_cu.gia_nuoc,
        phi_dv=qd_cu.phi_dv,
        so_nguoi_toi_da=qd_cu.so_nguoi_toi_da,
        nguoi_quan_ly_id=current_user.id
    )
    flash(f"Đã áp dụng lại mức giá từ QĐ #{qd_cu.id}!" if ok else msg, "success" if ok else "danger")
    return redirect('/quy-dinh')


# =========================
# UC03: LẬP HÓA ĐƠN THU TIỀN (Phần của bạn)
# =========================
@app.route('/hoa-don', methods=['GET', 'POST'])
@login_required
def hoa_don_view():
    if request.method == 'POST':
        hop_dong_id = request.form.get('hop_dong_id', type=int)
        thang_str = request.form.get('thang')  # Định dạng YYYY-MM từ <input type="month">
        chi_so_dien_moi = request.form.get('chi_so_dien_moi', type=int)
        chi_so_nuoc_moi = request.form.get('chi_so_nuoc_moi', type=int)

        if not thang_str:
            flash("Vui lòng chọn tháng lập hóa đơn!", "danger")
            return redirect('/hoa-don')

        nam, thang = map(int, thang_str.split('-'))

        ok, msg = dao.add_hoa_don(
            hop_dong_id=hop_dong_id,
            nam=nam,
            thang=thang,
            chi_so_dien_moi=chi_so_dien_moi,
            chi_so_nuoc_moi=chi_so_nuoc_moi,
            nguoi_quan_ly_id=current_user.id
        )
        flash(msg, 'success' if ok else 'danger')
        return redirect('/hoa-don')

    hop_dongs = dao.load_hop_dong_hieu_luc()
    hoa_dons = dao.load_hoa_don()
    qd_hien_hanh = dao.get_quy_dinh_hien_hanh()

    # Chuẩn bị sẵn chỉ số cũ cho từng hợp đồng để hiển thị gợi ý trên giao diện
    chi_so_cu_map = {}
    for hd in hop_dongs:
        chi_so_cu_map[hd.id] = dao.get_chi_so_cu_gan_nhat(hd.id)

    return render_template(
        'hoa_don.html',
        hop_dongs=hop_dongs,
        hoa_dons=hoa_dons,
        qd_hien_hanh=qd_hien_hanh,
        chi_so_cu_map=chi_so_cu_map
    )


@app.route('/hoa-don/thanh-toan/<int:hoa_don_id>', methods=['POST'])
@login_required
def thanh_toan_hoa_don_view(hoa_don_id):
    ok, msg = dao.thanh_toan_hoa_don(hoa_don_id)
    flash(msg, 'success' if ok else 'danger')
    return redirect('/hoa-don')


if __name__ == '__main__':
    with app.app_context():
        app.run(debug=True)


