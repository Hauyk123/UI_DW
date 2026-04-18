from flask import Flask, render_template, request, jsonify
import pyodbc

app = Flask(__name__)

# ── CẤU HÌNH KẾT NỐI SQL SERVER ──────────────────────────────
# Đảm bảo SERVER và DATABASE khớp với môi trường SQL Server của bạn
CONN_STR = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=DW_BanHang;"
    "Trusted_Connection=yes;"
)


def get_conn():
    return pyodbc.connect(CONN_STR)


# ── CONTEXT PROCESSOR ─────────────────────────────────────────
# Hàm này tự động truyền biến db_connected vào TẤT CẢ các file giao diện HTML
@app.context_processor
def inject_db_status():
    # Trong thực tế, bạn có thể dùng try/except với get_conn() để check thật.
    # Ở đây đang giả lập trạng thái luôn kết nối (True).
    return dict(db_connected=True)


# ── HÀM TRUY VẤN (MOCK DATA KHI CHƯA CÓ DB) ───────────────────
def query(sql, params=None):
    """Giả lập trả về kết quả dựa trên từ khóa trong câu lệnh SQL"""
    print(f"Đang giả lập chạy SQL: {sql[:60]}...")

    # 1. Giả lập Drill Down
    if "Cube_DoanhThu" in sql and "SUM(TongDoanhThu)" in sql:
        cols = ['Nam', 'Quy', 'Thang', 'DoanhThu', 'SoLuong']
        rows = [
            {'Nam': 2023, 'Quy': 4, 'Thang': 12, 'DoanhThu': 25000000, 'SoLuong': 5},
            {'Nam': 2024, 'Quy': 1, 'Thang': 1, 'DoanhThu': 10500000, 'SoLuong': 3},
            {'Nam': 2024, 'Quy': 2, 'Thang': 5, 'DoanhThu': 12000000, 'SoLuong': 1}
        ]
        return cols, rows

    # 2. Giả lập Pivot
    if "CASE WHEN LoaiKhachHang=N'Du lịch'" in sql:
        cols = ['Nam', 'Du lich', 'Buu dien', 'DL and BD', 'Thuong', 'TongCong']
        rows = [
            {'Nam': 2023, 'Du lich': 0, 'Buu dien': 0, 'DL and BD': 0, 'Thuong': 25000000, 'TongCong': 25000000},
            {'Nam': 2024, 'Du lich': 10500000, 'Buu dien': 4500000, 'DL and BD': 12000000, 'Thuong': 0,
             'TongCong': 27000000}
        ]
        return cols, rows

    # 3. Giả lập Dropdown cho 9 câu truy vấn
    if "SELECT DISTINCT MaKH" in sql:
        return ['MaKH', 'TenKhachHang'], [
            {'MaKH': 'KH001', 'TenKhachHang': 'Nguyễn Văn An'},
            {'MaKH': 'KH002', 'TenKhachHang': 'Trần Thị Bình'},
            {'MaKH': 'KH003', 'TenKhachHang': 'Lê Hoàng Cường'},
            {'MaKH': 'KH004', 'TenKhachHang': 'Phạm Mỹ Dung'}
        ]
    if "SELECT DISTINCT MaMH" in sql:
        return ['MaMH', 'MoTa'], [
            {'MaMH': 'MH001', 'MoTa': 'Tủ lạnh Inverter 200L'},
            {'MaMH': 'MH002', 'MoTa': 'Lò vi sóng có nướng'},
            {'MaMH': 'MH003', 'MoTa': 'Máy xay sinh tố'},
            {'MaMH': 'MH004', 'MoTa': 'Tivi 4K 55 inch'}
        ]
    if "SELECT DISTINCT MaThanhPho" in sql:
        return ['MaThanhPho', 'TenThanhPho'], [
            {'MaThanhPho': 'HCM', 'TenThanhPho': 'Hồ Chí Minh'},
            {'MaThanhPho': 'HN', 'TenThanhPho': 'Hà Nội'},
            {'MaThanhPho': 'DN', 'TenThanhPho': 'Đà Nẵng'}
        ]

    # 4. Giả lập biểu đồ Câu 9
    if "COUNT(*) AS SoLuong" in sql:
        return ['LoaiKhachHang', 'SoLuong'], [
            {'LoaiKhachHang': 'Du lịch', 'SoLuong': 45},
            {'LoaiKhachHang': 'Bưu điện', 'SoLuong': 30},
            {'LoaiKhachHang': 'Du lịch & Bưu điện', 'SoLuong': 25}
        ]

    # 5. Giả lập các dropdown ở màn Slice, Dice
    if "SELECT DISTINCT" in sql:
        if "LoaiKhachHang" in sql: return ['LoaiKhachHang'], [{'LoaiKhachHang': 'Du lịch'},
                                                              {'LoaiKhachHang': 'Bưu điện'},
                                                              {'LoaiKhachHang': 'Thường'}]
        if "Nam" in sql: return ['Nam'], [{'Nam': 2023}, {'Nam': 2024}]
        if "KichCo" in sql: return ['KichCo'], [{'KichCo': 'Lớn'}, {'KichCo': 'Vừa'}, {'KichCo': 'Nhỏ'}]
        if "TenThanhPho" in sql: return ['MaThanhPhoCH', 'TenThanhPho'], [
            {'MaThanhPhoCH': 'HCM', 'TenThanhPho': 'Hồ Chí Minh'}]
        if "MoTaMatHang" in sql: return ['MaMatHang', 'MoTaMatHang'], [{'MaMatHang': 'MH001', 'MoTaMatHang': 'Tủ lạnh'}]

    return ['Cột 1', 'Cột 2'], [{'Cột 1': 'Đang dùng data giả', 'Cột 2': 'Chưa map được câu SQL'}]


# ── ROUTES CHÍNH ──────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/drilldown')
def drilldown():
    # Logic Drilldown thực tế sẽ lấy theo args. Ở đây trả form rỗng do đang Mock.
    return render_template('drilldown.html', cols=[], rows=[], level='nam', nam=2024, quy=1)


@app.route('/rollup')
def rollup():
    return render_template('rollup.html', cols=[], rows=[], muc='cuahang', nam=2024)


@app.route('/slice')
def slice_view():
    return render_template('slice.html', cols=[], rows=[], loai_list=[], nam_list=[], kichco_list=[])


@app.route('/dice')
def dice_view():
    return render_template('dice.html', cols=[], rows=[], tp_list=[], mh_list=[], nam_list=[])


@app.route('/pivot')
def pivot_view():
    cols, rows = query("CASE WHEN LoaiKhachHang=N'Du lịch'")
    return render_template('pivot.html', cols=cols, rows=rows)


# ── 6. CÁC CÂU TRUY VẤN NGHIỆP VỤ (Q1 - Q9) ───────────────────
@app.route('/query/<int:qid>')
def run_query(qid):
    # Lấy tham số người dùng chọn từ URL, nếu không có thì gán mặc định
    makh = request.args.get('makh', 'KH001')
    mamh = request.args.get('mamh', 'MH001')
    matp = request.args.get('matp', 'HCM')
    nguong = request.args.get('nguong', 100, type=int)

    # Lấy danh sách đổ vào Dropdown
    _, kh_list = query("SELECT DISTINCT MaKH, TenKhachHang FROM Dim_KhachHang ORDER BY MaKH")
    _, mh_list = query("SELECT DISTINCT MaMH, MoTa FROM Dim_MatHang ORDER BY MaMH")
    _, tp_list = query("SELECT DISTINCT MaThanhPho, TenThanhPho FROM Dim_VPDD ORDER BY MaThanhPho")

    # Danh sách 9 câu truy vấn (Đã format \n để in ra thẻ <pre> cho đẹp)
    queries = {
        1: (
        "SELECT DISTINCT ch.MaCuaHang, vp.TenThanhPho, ch.Bang, ch.SDT, \n       mh.MaMH, mh.MoTa, mh.KichCo, mh.TrongLuong, mh.DonGia \nFROM Cube_TonKho tk \nJOIN Dim_CuaHang ch ON tk.MaCuaHang=ch.MaCuaHang \nJOIN Dim_VPDD vp ON tk.MaThanhPhoCH=vp.MaThanhPho \nJOIN Dim_MatHang mh ON tk.MaMatHang=mh.MaMH",
        []),
        2: (
        "SELECT DISTINCT fb.MaDon, kh.TenKhachHang, tg.Ngay AS NgayDat \nFROM Fact_BanHang fb \nJOIN Dim_KhachHang kh ON fb.MaKhachHang=kh.MaKH \nJOIN Dim_ThoiGian tg ON fb.TimeKey=tg.TimeKey \nWHERE kh.MaKH=? \nORDER BY NgayDat DESC",
        [makh]),
        3: (
        "SELECT DISTINCT ch.MaCuaHang, vp.TenThanhPho, ch.SDT, mh.MaMH, mh.MoTa \nFROM Fact_BanHang fb \nJOIN Dim_KhachHang kh ON fb.MaKhachHang=kh.MaKH \nJOIN Dim_CuaHang ch ON fb.MaCuaHang=ch.MaCuaHang \nJOIN Dim_VPDD vp ON ch.MaThanhPho=vp.MaThanhPho \nJOIN Dim_MatHang mh ON fb.MaMatHang=mh.MaMH \nWHERE kh.MaKH=?",
        [makh]),
        4: (
        "SELECT vp.TenThanhPho, vp.Bang, vp.DiaChi, ch.MaCuaHang, SUM(tk.TongTonKho) AS TonKho \nFROM Cube_TonKho tk \nJOIN Dim_CuaHang ch ON tk.MaCuaHang=ch.MaCuaHang \nJOIN Dim_VPDD vp ON ch.MaThanhPho=vp.MaThanhPho \nWHERE tk.MaMatHang=? \nGROUP BY vp.TenThanhPho, vp.Bang, vp.DiaChi, ch.MaCuaHang \nHAVING SUM(tk.TongTonKho) > ?",
        [mamh, nguong]),
        5: (
        "SELECT DISTINCT fb.MaDon, kh.TenKhachHang, mh.MaMH, mh.MoTa, ch.MaCuaHang, vp.TenThanhPho \nFROM Fact_BanHang fb \nJOIN Dim_KhachHang kh ON fb.MaKhachHang=kh.MaKH \nJOIN Dim_MatHang mh ON fb.MaMatHang=mh.MaMH \nJOIN Dim_CuaHang ch ON fb.MaCuaHang=ch.MaCuaHang \nJOIN Dim_VPDD vp ON ch.MaThanhPho=vp.MaThanhPho \nWHERE kh.MaKH=?",
        [makh]),
        6: (
        "SELECT kh.MaKH, kh.TenKhachHang, vp.TenThanhPho, vp.Bang \nFROM Dim_KhachHang kh \nJOIN Dim_VPDD vp ON kh.MaThanhPho=vp.MaThanhPho \nWHERE kh.MaKH=?",
        [makh]),
        7: (
        "SELECT ch.MaCuaHang, vp.TenThanhPho, SUM(tk.TongTonKho) AS TonKho \nFROM Cube_TonKho tk \nJOIN Dim_CuaHang ch ON tk.MaCuaHang=ch.MaCuaHang \nJOIN Dim_VPDD vp ON ch.MaThanhPho=vp.MaThanhPho \nWHERE tk.MaMatHang=? AND tk.MaThanhPhoCH=? \nGROUP BY ch.MaCuaHang, vp.TenThanhPho",
        [mamh, matp]),
        8: (
        "SELECT fb.MaDon, kh.TenKhachHang, mh.MaMH, mh.MoTa, \n       SUM(fb.SoLuongBan) AS SoLuong, \n       SUM(fb.DoanhThu) AS DoanhThu, \n       ch.MaCuaHang, vp.TenThanhPho \nFROM Fact_BanHang fb \nJOIN Dim_KhachHang kh ON fb.MaKhachHang=kh.MaKH \nJOIN Dim_MatHang mh ON fb.MaMatHang=mh.MaMH \nJOIN Dim_CuaHang ch ON fb.MaCuaHang=ch.MaCuaHang \nJOIN Dim_VPDD vp ON ch.MaThanhPho=vp.MaThanhPho \nWHERE kh.MaKH=? \nGROUP BY fb.MaDon, kh.TenKhachHang, mh.MaMH, mh.MoTa, ch.MaCuaHang, vp.TenThanhPho",
        [makh]),
        9: (
        "SELECT LoaiKhachHang, COUNT(*) AS SoLuong \nFROM Dim_KhachHang \nWHERE LoaiKhachHang IN (N'Du lịch', N'Bưu điện', N'Du lịch & Bưu điện') \nGROUP BY LoaiKhachHang",
        []),
    }

    if qid not in queries:
        return jsonify({'error': 'Truy vấn không hợp lệ'}), 404

    sql, params = queries[qid]
    cols, rows = query(sql, params)

    # Truyền cả raw_sql sang UI để hiển thị cho giảng viên xem
    return render_template('query_result.html', qid=qid, cols=cols, rows=rows,
                           makh=makh, mamh=mamh, matp=matp, nguong=nguong,
                           kh_list=kh_list, mh_list=mh_list, tp_list=tp_list,
                           raw_sql=sql)


if __name__ == '__main__':
    # Chạy Flask app trên port 5000
    app.run(debug=True, port=5000)