# Hệ thống Quản lý Chung cư Mini (qlccmapp)

## 1. Giới thiệu
Đồ án môn Công nghệ phần mềm - Ứng dụng web hỗ trợ người quản lý theo dõi căn hộ, lập hợp đồng thuê, lập hóa đơn thu tiền và xem báo cáo doanh thu.

## 2. Công nghệ sử dụng
- **Backend:** Python, Flask, SQLAlchemy, Flask-Login
- **Database:** MySQL (`qlccmdb`)
- **Frontend:** HTML/CSS, Jinja2

## 3. Hướng dẫn cài đặt và chạy
1. Clone repository về máy:
   `git clone <link-repo-cua-ban>`
2. Cài đặt các thư viện cần thiết:
   `pip install flask flask-sqlalchemy pymysql flask-login`
3. Cấu hình mật khẩu MySQL trong file `qlccmapp/__init__.py` và tạo database `qlccmdb`.
4. Chạy file `index.py` để khởi động ứng dụng.