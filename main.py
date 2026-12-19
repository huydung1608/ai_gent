"""Chạy Trợ lý Giám đốc trên dòng lệnh.

    python main.py
"""

import anthropic

from tro_ly import TroLyGiamDoc

HUONG_DAN = """\
=== TRỢ LÝ GIÁM ĐỐC ===
Nhập yêu cầu / giao việc cho trợ lý. Lệnh:
  /viec  – xem sổ công việc
  /moi   – bắt đầu cuộc trò chuyện mới
  /thoat – thoát
"""


def main() -> None:
    tro_ly = TroLyGiamDoc()
    print(HUONG_DAN)
    while True:
        try:
            lenh = input("\nGiám đốc> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not lenh:
            continue
        if lenh == "/thoat":
            break
        if lenh == "/moi":
            tro_ly.lam_moi()
            print("(Đã bắt đầu cuộc trò chuyện mới.)")
            continue
        if lenh == "/viec":
            ds = tro_ly.so.danh_sach()
            if not ds:
                print("Chưa có công việc nào.")
            for v in ds:
                print(f"#{v['id']:<3} [{v['trang_thai']:<10}] {v['bo_phan']:<10} {v['tieu_de']}")
            continue

        try:
            tra_loi = tro_ly.nhan_lenh(lenh)
        except anthropic.AuthenticationError:
            print("Lỗi: chưa đăng nhập hoặc API key không đúng (xem README).")
            continue
        except anthropic.RateLimitError:
            print("Lỗi: đang vượt giới hạn gọi API, thử lại sau ít phút.")
            continue
        except anthropic.APIStatusError as e:
            print(f"Lỗi API ({e.status_code}): {e.message}")
            continue
        except anthropic.APIConnectionError:
            print("Lỗi: không kết nối được tới máy chủ Anthropic.")
            continue
        print(f"\nTrợ lý> {tra_loi}")


if __name__ == "__main__":
    main()
