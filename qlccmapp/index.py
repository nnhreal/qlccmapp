import math
from flask import render_template, request, redirect, flash
from qlccmapp import app, dao, login
from flask_login import login_user, logout_user, login_required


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
        pages=math.ceil(dao.count_can_ho() / page_size),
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


if __name__ == '__main__':
    with app.app_context():
        app.run(debug=True)