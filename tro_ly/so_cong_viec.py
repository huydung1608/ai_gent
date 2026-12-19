"""Sổ công việc: lưu lại mọi việc trợ lý đã giao, để giám đốc xem lại sau."""

import json
import os
import threading
from datetime import datetime


class SoCongViec:
    def __init__(self, duong_dan: str):
        self.duong_dan = duong_dan
        self._khoa = threading.Lock()
        os.makedirs(os.path.dirname(duong_dan) or ".", exist_ok=True)
        if not os.path.exists(duong_dan):
            self._ghi([])

    def _doc(self) -> list[dict]:
        with open(self.duong_dan, encoding="utf-8") as f:
            return json.load(f)

    def _ghi(self, ds: list[dict]) -> None:
        with open(self.duong_dan, "w", encoding="utf-8") as f:
            json.dump(ds, f, ensure_ascii=False, indent=2)

    def tao(self, bo_phan: str, tieu_de: str, noi_dung: str, uu_tien: str) -> dict:
        with self._khoa:
            ds = self._doc()
            viec = {
                "id": (max((v["id"] for v in ds), default=0) + 1),
                "thoi_gian_giao": datetime.now().isoformat(timespec="seconds"),
                "bo_phan": bo_phan,
                "tieu_de": tieu_de,
                "noi_dung": noi_dung,
                "uu_tien": uu_tien,
                "trang_thai": "dang_lam",
                "bao_cao": None,
            }
            ds.append(viec)
            self._ghi(ds)
            return viec

    def cap_nhat(self, id_viec: int, trang_thai: str, bao_cao: str) -> None:
        with self._khoa:
            ds = self._doc()
            for v in ds:
                if v["id"] == id_viec:
                    v["trang_thai"] = trang_thai
                    v["bao_cao"] = bao_cao
                    v["thoi_gian_xong"] = datetime.now().isoformat(timespec="seconds")
            self._ghi(ds)

    def danh_sach(self, bo_phan: str | None = None) -> list[dict]:
        with self._khoa:
            ds = self._doc()
        if bo_phan:
            ds = [v for v in ds if v["bo_phan"] == bo_phan]
        return ds

    def lay(self, id_viec: int) -> dict | None:
        return next((v for v in self.danh_sach() if v["id"] == id_viec), None)
