# Trợ lý Giám đốc (AI Agent)

Một hệ thống nhiều agent chạy bằng Claude:

```
Giám đốc (bạn)
   │  giao việc / hỏi tiến độ
   ▼
Trợ lý Giám đốc ── hiểu yêu cầu, chia nhỏ, giao việc, kiểm tra, tổng hợp báo cáo
   │
   ├──► Phòng Kỹ thuật / IT  (agent riêng, trả báo cáo về cho trợ lý)
   └──► ... (thêm bộ phận khi cần)
```

- Trợ lý tự quyết định việc nào cần giao, giao cho bộ phận nào; nhiều việc độc lập được các bộ phận làm **song song**.
- Mọi việc đã giao được ghi vào **sổ công việc**, nên có thể hỏi lại "việc #3 thế nào rồi?".
- Có hai cách chạy: **Cách 1** dùng gói Claude đang có (khuyên dùng), **Cách 2** là chương trình Python dùng Claude API (tính phí riêng).

## Cách 1 — Dùng trên claude.ai, theo gói Claude đang có (không cần API key)

Repo có sẵn `CLAUDE.md` (biến Claude thành Trợ lý Giám đốc) và `.claude/agents/` (mỗi file
là một bộ phận). Chỉ tính vào giới hạn sử dụng của gói Claude, không tốn thêm tiền.

1. Gộp pull request vào nhánh `main` (để các file trên nằm ở nhánh chính).
2. Vào **claude.ai/code**, chọn repository `ai_gent`, bắt đầu phiên mới.
3. Giao việc như bình thường, ví dụ:
   *"Công ty cần website bán hàng trong 2 tháng, ngân sách 200 triệu. Lên kế hoạch giúp anh."*
   Trợ lý sẽ giao cho Phòng Kỹ thuật, nhận báo cáo, tổng hợp lại và ghi vào
   `cong_viec/so-cong-viec.md`; báo cáo chi tiết nằm ở `cong_viec/bao-cao/`.

Dùng được cả trên Claude Code ở máy tính (mở thư mục repo rồi gõ `claude`).

Thêm bộ phận mới: xem `huong-dan/mau-bo-phan.md`.

Chỉ muốn chat thường trong claude.ai (không cần repo)? Xem `huong-dan/claude-ai-project.md`.

## Cách 2 — Chương trình Python chạy độc lập (cần API key, tính phí riêng)

Ở cách này, sổ công việc lưu ở `du_lieu/cong_viec.json`, và các bộ phận chỉ soạn thảo (kế hoạch, giải pháp, code, tài liệu), không thao tác được vào hệ thống thật.

### Cài đặt

Cần Python 3.10 trở lên.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows (cmd): .venv\Scripts\activate
pip install -r requirements.txt
```

Đăng nhập Anthropic (chọn 1 trong 2):

```bash
ant auth login                    # đăng nhập bằng trình duyệt (tài khoản Claude Console)
```

```bash
export ANTHROPIC_API_KEY=sk-ant-...   # hoặc dùng API key lấy ở console.anthropic.com
```

### Sử dụng

```bash
python main.py
```

Ví dụ:

```
Giám đốc> Công ty cần xây website bán hàng trong 2 tháng, ngân sách 200 triệu. Lên kế hoạch giúp anh.
  → Giao việc #1 cho Phòng Kỹ thuật / IT: Kế hoạch xây dựng website bán hàng
  ✓ Phòng Kỹ thuật / IT đã nộp báo cáo việc #1
Trợ lý> Thưa anh Giám đốc, phòng IT đề xuất ...
```

Lệnh trong chương trình: `/viec` xem sổ công việc, `/moi` bắt đầu cuộc trò chuyện mới, `/thoat` thoát.

Dùng trong code Python khác:

```python
from tro_ly import TroLyGiamDoc

tro_ly = TroLyGiamDoc()
print(tro_ly.nhan_lenh("Kiểm tra giúp anh tình hình bảo mật hệ thống email"))
```

### Thêm bộ phận mới

Với chương trình Python: mở `tro_ly/cau_hinh.py`, thêm một mục vào `BO_PHAN` (đã có ví dụ Phòng Kinh doanh ở cuối file):

```python
"nhan_su": {
    "ten": "Phòng Nhân sự",
    "mo_ta": "Tuyển dụng, đào tạo, chính sách, lương thưởng.",
    "huong_dan": "Bạn là Trưởng phòng Nhân sự ... (cách làm việc, định dạng báo cáo)",
},
```

Trợ lý tự biết có bộ phận mới, không cần sửa gì khác.

### Cấu trúc

| File | Vai trò |
|---|---|
| `main.py` | Giao diện dòng lệnh |
| `tro_ly/cau_hinh.py` | Model, mức suy nghĩ, danh sách bộ phận |
| `tro_ly/tro_ly_giam_doc.py` | Agent Trợ lý: vòng lặp gọi công cụ `giao_viec`, `xem_cong_viec`, `xem_bao_cao` |
| `tro_ly/bo_phan.py` | Agent của từng bộ phận |
| `tro_ly/so_cong_viec.py` | Lưu sổ công việc ra file JSON |

### Chi phí

Mỗi lần giao việc gồm ít nhất 2 lượt gọi model (trợ lý + bộ phận), dùng `claude-opus-5-5`.
Muốn tiết kiệm: đổi `MODEL = "claude-haiku-5-5"` trong `cau_hinh.py` (rẻ hơn khoảng 40 lần),
hoặc hạ `EFFORT_BO_PHAN` xuống `medium` / `low`.
