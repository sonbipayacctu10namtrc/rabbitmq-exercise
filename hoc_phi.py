"""Subscriber HỌC PHÍ: cộng số tín chỉ x đơn giá, in tổng tiền.

  python hoc_phi.py                      bản đúng (queue bền, chống cộng trùng)
  python hoc_phi.py --tam                queue tạm, tắt là mất thông báo (câu 3)
  python hoc_phi.py --khong-chong-trung  bản lỗi, cộng trùng (câu 5)
"""
import argparse

from chung import in_ra, lang_nghe, mo_csdl, tien

DON_GIA = 500_000  # đồng / tín chỉ

p = argparse.ArgumentParser()
p.add_argument("--hang-doi", default="q.hoc_phi")
p.add_argument("--tam", action="store_true")
p.add_argument("--khong-chong-trung", action="store_true")
a = p.parse_args()

db = mo_csdl("hoc_phi.db")
db.execute("CREATE TABLE IF NOT EXISTS hoc_phi (ma_sv TEXT PRIMARY KEY, tong INTEGER NOT NULL)")
db.execute("CREATE TABLE IF NOT EXISTS da_xu_ly (ma_thong_bao TEXT PRIMARY KEY)")


def xu_ly(tb):
    so_tien = tb["so_tin_chi"] * DON_GIA
    with db:  # ghi mã thông báo và cộng tiền trong CÙNG một transaction
        moi = db.execute("INSERT OR IGNORE INTO da_xu_ly VALUES (?)", (tb["ma_thong_bao"],)).rowcount
        if not moi and not a.khong_chong_trung:
            in_ra(f"BỎ QUA thông báo trùng {tb['ma_thong_bao']} ({tb['ma_mon']})")
            return
        db.execute(
            "INSERT INTO hoc_phi VALUES (?, ?) "
            "ON CONFLICT (ma_sv) DO UPDATE SET tong = tong + excluded.tong",
            (tb["ma_sv"], so_tien),
        )
    tong = db.execute("SELECT tong FROM hoc_phi WHERE ma_sv = ?", (tb["ma_sv"],)).fetchone()[0]
    in_ra(f"{tb['ma_sv']} +{tien(so_tien)} ({tb['ma_mon']}) => TỔNG {tien(tong)}")


lang_nghe("Học phí", a.hang_doi, xu_ly, tam=a.tam)
