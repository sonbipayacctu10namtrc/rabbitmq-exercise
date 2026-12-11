"""Subscriber EMAIL: in "Đã gửi email cho SV..."."""
import argparse

from chung import in_ra, lang_nghe


def xu_ly(tb):
    in_ra(f"Đã gửi email cho {tb['ma_sv']}: đăng ký {tb['ma_mon']} thành công")


p = argparse.ArgumentParser()
p.add_argument("--hang-doi", default="q.email")
lang_nghe("Email", p.parse_args().hang_doi, xu_ly)
