import pyodbc

# ── CẤU HÌNH KẾT NỐI (Đảm bảo SERVER khớp với máy của bạn) ──
SERVER = "localhost"
DRIVER = "{ODBC Driver 17 for SQL Server}"


def get_connection(db_name="master"):
    """Tạo kết nối với autocommit=True để chạy được các lệnh CREATE/DROP"""
    conn_str = f"DRIVER={DRIVER};SERVER={SERVER};DATABASE={db_name};Trusted_Connection=yes;"
    return pyodbc.connect(conn_str, autocommit=True)


def setup_database():
    print("🚀 BẮT ĐẦU KHỞI TẠO CƠ SỞ DỮ LIỆU...")

    # 1. TẠO DATABASE (Kết nối vào master)
    try:
        conn = get_connection("master")
        cursor = conn.cursor()
        print("➤ Kiểm tra và tạo Database [DW_BanHang]...")
        # Bỏ qua lỗi nếu DB đã tồn tại
        try:
            cursor.execute("CREATE DATABASE DW_BanHang")
            print("   ✅ Đã tạo mới Database.")
        except pyodbc.Error:
            print("   ⚡ Database đã tồn tại. Đang ghi đè dữ liệu mới...")
        conn.close()
    except Exception as e:
        print(f"❌ Lỗi kết nối SQL Server: {e}")
        return

    # 2. TẠO BẢNG & ĐỔ DỮ LIỆU (Kết nối vào DW_BanHang)
    conn = get_connection("DW_BanHang")
    cursor = conn.cursor()

    # Danh sách các lệnh SQL cần chạy lần lượt
    # Lưu ý: Lệnh DROP giúp bạn có thể chạy file này nhiều lần mà không bị lỗi trùng lặp
    queries = [
        # --- Xóa Views và Bảng cũ nếu có ---
        "DROP VIEW IF EXISTS Cube_DoanhThu;",
        "DROP VIEW IF EXISTS Cube_TonKho;",
        "DROP TABLE IF EXISTS Fact_BanHang;",
        "DROP TABLE IF EXISTS Fact_Kho;",
        "DROP TABLE IF EXISTS Dim_VPDD;",
        "DROP TABLE IF EXISTS Dim_CuaHang;",
        "DROP TABLE IF EXISTS Dim_MatHang;",
        "DROP TABLE IF EXISTS Dim_KhachHang;",
        "DROP TABLE IF EXISTS Dim_ThoiGian;",

        # --- Tạo Bảng ---
        print("➤ Đang tạo các bảng Dimension và Fact..."),
        """
        CREATE TABLE Dim_VPDD (MaThanhPho VARCHAR(10) PRIMARY KEY, TenThanhPho NVARCHAR(100), Bang NVARCHAR(100), DiaChi NVARCHAR(200));
        """,
        """
        CREATE TABLE Dim_CuaHang (MaCuaHang VARCHAR(10) PRIMARY KEY, MaThanhPho VARCHAR(10), Bang NVARCHAR(100), SDT VARCHAR(20));
        """,
        """
        CREATE TABLE Dim_MatHang (MaMH VARCHAR(10) PRIMARY KEY, MoTa NVARCHAR(200), KichCo NVARCHAR(50), TrongLuong DECIMAL(10,2), DonGia DECIMAL(15,2));
        """,
        """
        CREATE TABLE Dim_KhachHang (MaKH VARCHAR(10) PRIMARY KEY, TenKhachHang NVARCHAR(100), LoaiKhachHang NVARCHAR(50), MaThanhPho VARCHAR(10));
        """,
        """
        CREATE TABLE Dim_ThoiGian (TimeKey INT PRIMARY KEY, Ngay DATE, Thang INT, Quy INT, Nam INT);
        """,
        """
        CREATE TABLE Fact_BanHang (MaDon VARCHAR(15), MaKhachHang VARCHAR(10), MaMatHang VARCHAR(10), MaCuaHang VARCHAR(10), TimeKey INT, SoLuongBan INT, DoanhThu DECIMAL(15,2));
        """,
        """
        CREATE TABLE Fact_Kho (MaMatHang VARCHAR(10), MaCuaHang VARCHAR(10), TimeKey INT, TonKho INT);
        """,

        # --- Chèn Dữ Liệu giả lập ---
        print("➤ Đang chèn dữ liệu mẫu (Dummy Data)..."),
        """
        INSERT INTO Dim_VPDD VALUES 
        ('HCM', N'Hồ Chí Minh', N'Miền Nam', N'123 Lê Lợi, Q1'),
        ('HN', N'Hà Nội', N'Miền Bắc', N'456 Tràng Tiền, Hoàn Kiếm'),
        ('DN', N'Đà Nẵng', N'Miền Trung', N'789 Nguyễn Văn Linh');
        """,
        """
        INSERT INTO Dim_CuaHang VALUES 
        ('CH01', 'HCM', N'Miền Nam', '0901111111'),
        ('CH02', 'HCM', N'Miền Nam', '0902222222'),
        ('CH03', 'HN', N'Miền Bắc', '0903333333'),
        ('CH04', 'DN', N'Miền Trung', '0904444444');
        """,
        """
        INSERT INTO Dim_MatHang VALUES 
        ('MH001', N'Tủ lạnh Inverter 200L', N'Lớn', 45.5, 5000000),
        ('MH002', N'Lò vi sóng có nướng', N'Vừa', 12.0, 1500000),
        ('MH003', N'Máy xay sinh tố', N'Nhỏ', 2.5, 500000),
        ('MH004', N'Tivi 4K 55 inch', N'Lớn', 15.0, 12000000);
        """,
        """
        INSERT INTO Dim_KhachHang VALUES 
        ('KH001', N'Nguyễn Văn An', N'Du lịch', 'HCM'),
        ('KH002', N'Trần Thị Bình', N'Bưu điện', 'HN'),
        ('KH003', N'Lê Hoàng Cường', N'Du lịch & Bưu điện', 'DN'),
        ('KH004', N'Phạm Mỹ Dung', N'Thường', 'HCM');
        """,
        """
        INSERT INTO Dim_ThoiGian VALUES 
        (20240101, '2024-01-01', 1, 1, 2024),
        (20240215, '2024-02-15', 2, 1, 2024),
        (20240520, '2024-05-20', 5, 2, 2024),
        (20240810, '2024-08-10', 8, 3, 2024),
        (20231201, '2023-12-01', 12, 4, 2023);
        """,
        """
        INSERT INTO Fact_BanHang VALUES 
        ('DON001', 'KH001', 'MH001', 'CH01', 20240101, 2, 10000000),
        ('DON001', 'KH001', 'MH003', 'CH01', 20240101, 1, 500000),
        ('DON002', 'KH002', 'MH002', 'CH03', 20240215, 3, 4500000),
        ('DON003', 'KH003', 'MH004', 'CH04', 20240520, 1, 12000000),
        ('DON004', 'KH004', 'MH001', 'CH02', 20231201, 5, 25000000);
        """,
        """
        INSERT INTO Fact_Kho VALUES 
        ('MH001', 'CH01', 20240810, 50),
        ('MH002', 'CH01', 20240810, 120),
        ('MH003', 'CH02', 20240810, 300),
        ('MH001', 'CH03', 20240810, 45),
        ('MH004', 'CH04', 20240810, 20);
        """,

        # --- Tạo Views giả lập khối Cube ---
        print("➤ Đang tạo OLAP Cubes (Views)..."),
        """
        CREATE VIEW Cube_DoanhThu AS
        SELECT tg.Nam, tg.Quy, tg.Thang, kh.LoaiKhachHang, mh.KichCo, fb.SoLuongBan AS TongSoLuongBan, fb.DoanhThu AS TongDoanhThu
        FROM Fact_BanHang fb
        JOIN Dim_ThoiGian tg ON fb.TimeKey = tg.TimeKey
        JOIN Dim_KhachHang kh ON fb.MaKhachHang = kh.MaKH
        JOIN Dim_MatHang mh ON fb.MaMatHang = mh.MaMH;
        """,
        """
        CREATE VIEW Cube_TonKho AS
        SELECT ch.MaCuaHang, vp.TenThanhPho, vp.Bang, mh.MaMH AS MaMatHang, mh.MoTa AS MoTaMatHang, mh.KichCo, vp.MaThanhPho AS MaThanhPhoCH, tg.Nam, tg.Quy, tg.Thang, fk.TonKho AS TongTonKho
        FROM Fact_Kho fk
        JOIN Dim_CuaHang ch ON fk.MaCuaHang = ch.MaCuaHang
        JOIN Dim_VPDD vp ON ch.MaThanhPho = vp.MaThanhPho
        JOIN Dim_MatHang mh ON fk.MaMatHang = mh.MaMH
        JOIN Dim_ThoiGian tg ON fk.TimeKey = tg.TimeKey;
        """
    ]

    # Thực thi tuần tự các lệnh
    for q in queries:
        if q is None: continue
        try:
            cursor.execute(q)
        except pyodbc.Error as e:
            print(f"❌ Lỗi khi chạy lệnh: {e}")

    print("🎉 HOÀN TẤT! CƠ SỞ DỮ LIỆU ĐÃ SẴN SÀNG.")
    conn.close()


if __name__ == "__main__":
    setup_database()