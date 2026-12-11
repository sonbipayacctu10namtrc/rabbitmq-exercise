"""Subscriber THỜI KHÓA BIỂU: thêm môn, in danh sách môn của sinh viên."""
import argparse

from chung import in_ra, lang_nghe, mo_csdl

p = argparse.ArgumentParser()
p.add_argument("--hang-doi", default="q.tkb")
a = p.parse_args()

db = mo_csdl("tkb.db")
# Khóa chính (sv, môn) nên nhận trùng cũng không thêm môn 2 lần
db.execute("CREATE TABLE IF NOT EXISTS tkb (ma_sv TEXT, ma_mon TEXT, PRIMARY KEY (ma_sv, ma_mon))")


def xu_ly(tb):
    with db:
        db.execute("INSERT OR IGNORE INTO tkb VALUES (?, ?)", (tb["ma_sv"], tb["ma_mon"]))
    ds = db.execute("SELECT ma_mon FROM tkb WHERE ma_sv = ? ORDER BY rowid", (tb["ma_sv"],))
    in_ra(f"Môn của {tb['ma_sv']}: {', '.join(m for (m,) in ds)}")


lang_nghe("Thời khóa biểu", a.hang_doi, xu_ly)
