
# CafeShop (Flask + PostgreSQL + IIS)

## 1) Cài đặt
```bash
cd D:\CafeShop
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## 2) Tạo DB PostgreSQL
- Tạo database `cafeshop`.
- Đổi `yourpassword` trong `app.py` hoặc đặt biến môi trường `DATABASE_URL`.

## 3) Chạy thử local
```bash
set DATABASE_URL=postgresql+psycopg2://postgres:yourpassword@localhost:5432/cafeshop
set SECRET_KEY=change-me
python app.py
# mở http://localhost:5000
```

## 4) Deploy IIS (FastCGI)
- Bật Windows Features: IIS + CGI.
- Cài URL Rewrite (tùy chọn).
- `.venv\Scripts\python.exe -m wfastcgi enable`
- Tạo Application Pool (No Managed Code), tạo Site trỏ tới thư mục này.
- Mở `web.config` và **chỉnh đúng đường dẫn** `scriptProcessor` & `PYTHONPATH` theo máy bạn.
- Cấp quyền đọc/execute cho tài khoản App Pool trên thư mục.

## 5) Salesforce
- Đăng ký Developer Edition, đăng nhập Setup để có ảnh minh chứng.
