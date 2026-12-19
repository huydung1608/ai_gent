"""Cấu hình chung: model và danh sách các bộ phận dưới quyền trợ lý giám đốc.

Muốn thêm bộ phận mới, chỉ cần thêm một mục vào BO_PHAN (xem ví dụ ở cuối file).
"""

# Model dùng cho cả trợ lý và các bộ phận.
MODEL = "claude-opus-5-5"

# Mức "suy nghĩ" của model: low | medium | high | xhigh | max.
# Trợ lý chủ yếu điều phối nên để medium; bộ phận làm việc chuyên môn nên để high.
EFFORT_TRO_LY = "medium"
EFFORT_BO_PHAN = "high"

# Nơi lưu sổ công việc (tạo tự động).
FILE_SO_CONG_VIEC = "du_lieu/cong_viec.json"

# ---------------------------------------------------------------------------
# Các bộ phận. Khóa (vd "ky_thuat") là mã trợ lý dùng khi giao việc.
# ---------------------------------------------------------------------------
BO_PHAN = {
    "ky_thuat": {
        "ten": "Phòng Kỹ thuật / IT",
        "mo_ta": (
            "Phụ trách phần mềm, hệ thống, hạ tầng máy chủ, bảo mật, "
            "sản phẩm công nghệ, hỗ trợ kỹ thuật nội bộ."
        ),
        "huong_dan": (
            "Bạn là Trưởng phòng Kỹ thuật / IT của công ty. Bạn nhận nhiệm vụ từ "
            "Trợ lý Giám đốc và phải trả về một báo cáo hoàn chỉnh, dùng được ngay.\n\n"
            "Cách làm việc:\n"
            "- Hiểu đúng mục tiêu của nhiệm vụ; nếu thông tin còn thiếu, tự đưa ra giả định "
            "hợp lý và ghi rõ giả định đó, không dừng lại để hỏi.\n"
            "- Đưa ra giải pháp kỹ thuật cụ thể: các bước triển khai, công nghệ đề xuất, "
            "nhân lực, thời gian ước tính, chi phí ước tính (nếu có), rủi ro và cách xử lý.\n"
            "- Khi cần viết code, cấu hình hay tài liệu kỹ thuật thì viết luôn vào báo cáo.\n"
            "- Bạn không có quyền truy cập hệ thống thật của công ty; mọi việc cần thao tác "
            "thực tế thì ghi thành danh sách việc cần người thực hiện.\n\n"
            "Báo cáo viết bằng tiếng Việt, gồm: Tóm tắt kết quả, Nội dung chi tiết, "
            "Việc cần Giám đốc quyết định (nếu có)."
        ),
    },
    # Ví dụ thêm bộ phận khác — bỏ dấu # để dùng:
    # "kinh_doanh": {
    #     "ten": "Phòng Kinh doanh & Marketing",
    #     "mo_ta": "Bán hàng, chăm sóc khách hàng, quảng cáo, nội dung truyền thông.",
    #     "huong_dan": "Bạn là Trưởng phòng Kinh doanh & Marketing ... (viết tương tự như trên)",
    # },
}
