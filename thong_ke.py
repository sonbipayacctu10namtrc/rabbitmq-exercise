"""Subscriber THỐNG KÊ sĩ số từng môn (câu 4): thêm mới mà không sửa dang_ky.py."""
from chung import in_ra, lang_nghe, mo_csdl

db = mo_csdl("thong_ke.db")
db.execute("CREATE TABLE IF NOT EXISTS si_so (ma_mon TEXT, ma_sv TEXT, PRIMARY KEY (ma_mon, ma_sv))")


def xu_ly(tb):
    with db:
        db.execute("INSERT OR IGNORE INTO si_so VALUES (?, ?)", (tb["ma_mon"], tb["ma_sv"]))
    ds = db.execute("SELECT ma_mon, COUNT(*) FROM si_so GROUP BY ma_mon ORDER BY ma_mon")
    in_ra("Sĩ số: " + ", ".join(f"{m}={n}" for m, n in ds))


lang_nghe("Thống kê", "q.thong_ke", xu_ly)
