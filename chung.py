"""Phần dùng chung: kết nối RabbitMQ và vòng lặp nhận thông báo của subscriber."""
import json
import sqlite3
import time
from datetime import datetime
from pathlib import Path

import pika
from pika.exceptions import AMQPConnectionError

EXCHANGE = "dang-ky"  # exchange kiểu fanout: chép mỗi message vào MỌI queue đang gắn
DATA = Path(__file__).parent / "data"


def in_ra(noi_dung):
    print(f"[{datetime.now():%H:%M:%S}] {noi_dung}", flush=True)


def tien(so):
    return f"{so:,}".replace(",", ".") + "đ"


def mo_csdl(ten):
    DATA.mkdir(exist_ok=True)
    return sqlite3.connect(DATA / ten)


def ket_noi():
    conn = pika.BlockingConnection(pika.ConnectionParameters("localhost"))
    ch = conn.channel()
    # durable: exchange còn nguyên sau khi RabbitMQ khởi động lại
    ch.exchange_declare(EXCHANGE, exchange_type="fanout", durable=True)
    return conn, ch


def lang_nghe(ten, hang_doi, xu_ly, tam=False):
    """Nhận thông báo từ `hang_doi`, mỗi thông báo gọi xu_ly(tb).

    tam=True: dùng queue tạm, bị xóa khi chương trình tắt (minh họa câu 3).
    """

    def khi_nhan(ch, method, props, body):
        try:
            tb = json.loads(body)
            xu_ly(tb)
        except (ValueError, KeyError, TypeError) as e:
            in_ra(f"Thông báo hỏng, bỏ qua: {e!r}")
            ch.basic_reject(method.delivery_tag, requeue=False)
            return
        # Ack thủ công: CHỈ báo xong sau khi đã xử lý. Tắt giữa chừng thì
        # RabbitMQ chưa nhận được ack nên sẽ giao lại.
        ch.basic_ack(method.delivery_tag)

    while True:
        try:
            _, ch = ket_noi()
            if tam:
                q = ch.queue_declare("", exclusive=True).method.queue
            else:
                q = ch.queue_declare(hang_doi, durable=True).method.queue
            ch.queue_bind(q, EXCHANGE)
            ch.basic_qos(prefetch_count=1)
            ch.basic_consume(q, khi_nhan)  # auto_ack mặc định là False
            in_ra(f"{ten} đang chờ ở hàng đợi '{q}'" + (" (TẠM)" if tam else ""))
            ch.start_consuming()
        except AMQPConnectionError:
            in_ra("Mất kết nối RabbitMQ, thử lại sau 2 giây...")
            time.sleep(2)
        except KeyboardInterrupt:
            in_ra(f"{ten} đã tắt")
            return
