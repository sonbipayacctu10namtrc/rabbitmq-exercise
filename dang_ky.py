"""Publisher ĐĂNG KÝ: chỉ gửi thông báo lên exchange, không biết ai sẽ nhận.

  python dang_ky.py SV01 INT3105:3             đăng ký 1 môn (mã môn:số tín chỉ)
  python dang_ky.py SV01 INT3105:3 MAT1101:4   đăng ký nhiều môn
  python dang_ky.py --danh-sach                xem các thông báo đã gửi
  python dang_ky.py --gui-lai [mã]             gửi lại thông báo cũ (mặc định: cái cuối)
"""
import argparse
import json
import sys
import uuid

import pika
from pika.exceptions import UnroutableError

from chung import DATA, EXCHANGE, in_ra, ket_noi

NHAT_KY = DATA / "da_gui.jsonl"


def doc_nhat_ky():
    if not NHAT_KY.exists():
        return []
    return [json.loads(dong) for dong in NHAT_KY.read_text().splitlines()]


def gui(ch, tb, nhan):
    mo_ta = f"{tb['ma_thong_bao']} | {tb['ma_sv']} - {tb['ma_mon']} ({tb['so_tin_chi']} TC)"
    try:
        ch.basic_publish(
            EXCHANGE,
            routing_key="",  # fanout không dùng routing key
            body=json.dumps(tb),
            properties=pika.BasicProperties(
                message_id=tb["ma_thong_bao"],
                content_type="application/json",
                delivery_mode=pika.DeliveryMode.Persistent,  # ghi xuống đĩa
            ),
            mandatory=True,
        )
        in_ra(f"{nhan} {mo_ta}")
    except UnroutableError:
        in_ra(f"CẢNH BÁO: chưa có hàng đợi nào gắn vào '{EXCHANGE}', mất {mo_ta}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("ma_sv", nargs="?")
    p.add_argument("mon", nargs="*", help="dạng MÃ_MÔN:SỐ_TÍN_CHỈ")
    p.add_argument("--gui-lai", nargs="?", const="cuoi", metavar="MÃ")
    p.add_argument("--danh-sach", action="store_true")
    a = p.parse_args()

    if a.danh_sach:
        for tb in doc_nhat_ky():
            print(tb)
        return

    if a.gui_lai:
        cu = [tb for tb in doc_nhat_ky() if a.gui_lai in ("cuoi", tb["ma_thong_bao"])]
        if not cu:
            sys.exit("Không tìm thấy thông báo cũ để gửi lại")
        ds, nhan = cu[-1:], "GỬI LẠI"
    else:
        if not a.ma_sv or not a.mon:
            p.error("cần mã sinh viên và ít nhất một môn, ví dụ: SV01 INT3105:3")
        ds, nhan = [], "Đã gửi"
        for m in a.mon:
            ma_mon, _, tc = m.partition(":")
            if not ma_mon or not tc.isdigit() or int(tc) == 0:
                p.error(f"môn '{m}' sai dạng, phải là MÃ_MÔN:SỐ_TÍN_CHỈ")
            ds.append({
                "ma_thong_bao": uuid.uuid4().hex[:8],  # mã riêng của thông báo
                "ma_sv": a.ma_sv,
                "ma_mon": ma_mon,
                "so_tin_chi": int(tc),
            })

    conn, ch = ket_noi()
    ch.confirm_delivery()  # chờ RabbitMQ xác nhận đã nhận
    for tb in ds:
        gui(ch, tb, nhan)
        if not a.gui_lai:
            DATA.mkdir(exist_ok=True)
            with NHAT_KY.open("a") as f:
                f.write(json.dumps(tb) + "\n")
    conn.close()


if __name__ == "__main__":
    main()
