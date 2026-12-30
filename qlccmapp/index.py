import math
from flask import render_template, request, redirect, flash
from qlccmapp import app, dao, login
from flask_login import login_user, logout_user, login_required


@app.route('/')
@login_required
def index():
    can_hos = dao.load_can_ho(
        kw=request.args.get('kw'),
        tinh_trang=request.args.get('tinh_trang'),
        page=int(request.args.get('page', 1))
    )

    page_size = app.config['PAGE_SIZE']

    return render_template(
        'index.html',
        can_hos=can_hos,
        pages=math.ceil(dao.count_can_ho() / page_size)
    )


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