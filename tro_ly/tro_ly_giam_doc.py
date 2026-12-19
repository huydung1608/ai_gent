"""Trợ lý Giám đốc: nhận việc từ giám đốc, chia nhỏ, giao cho các bộ phận và tổng hợp báo cáo."""

import json
from concurrent.futures import ThreadPoolExecutor
from typing import Callable

import anthropic

from . import cau_hinh
from .bo_phan import BoPhan, lay_van_ban
from .so_cong_viec import SoCongViec


def _tao_system_prompt(bo_phan: dict[str, BoPhan]) -> str:
    ds = "\n".join(f"- {bp.ma}: {bp.ten} — {bp.mo_ta}" for bp in bo_phan.values())
    return (
        "Bạn là Trợ lý Giám đốc của công ty. Người đang nói chuyện với bạn là Giám đốc.\n\n"
        "Nhiệm vụ của bạn:\n"
        "1. Tiếp nhận yêu cầu của Giám đốc, hiểu rõ mục tiêu.\n"
        "2. Chia yêu cầu thành các nhiệm vụ cụ thể và giao cho đúng bộ phận bằng công cụ "
        "giao_viec. Mỗi nhiệm vụ phải ghi rõ: mục tiêu, bối cảnh, yêu cầu đầu ra, hạn chót "
        "(nếu Giám đốc có nói). Các nhiệm vụ độc lập với nhau thì giao cùng lúc.\n"
        "3. Đọc báo cáo các bộ phận gửi về, kiểm tra xem đã đáp ứng yêu cầu chưa; nếu thiếu "
        "thì giao bổ sung.\n"
        "4. Tổng hợp và báo cáo lại cho Giám đốc ngắn gọn, rõ ràng: kết quả chính, việc đã "
        "giao cho ai, những điểm cần Giám đốc quyết định.\n\n"
        "Quy tắc:\n"
        "- Câu hỏi đơn giản, chào hỏi, hay việc không thuộc bộ phận nào thì tự trả lời, "
        "không cần giao việc.\n"
        "- Nếu yêu cầu quá mơ hồ đến mức không thể giao việc, hỏi lại Giám đốc một câu ngắn.\n"
        "- Khi Giám đốc hỏi tiến độ hoặc việc cũ, dùng xem_cong_viec / xem_bao_cao.\n"
        "- Luôn trả lời bằng tiếng Việt, xưng 'em', gọi 'anh/chị Giám đốc'.\n\n"
        f"Các bộ phận hiện có:\n{ds}"
    )


class TroLyGiamDoc:
    def __init__(
        self,
        client: anthropic.Anthropic | None = None,
        bao_tien_do: Callable[[str], None] = print,
    ):
        self.client = client or anthropic.Anthropic()
        self.bao_tien_do = bao_tien_do
        self.so = SoCongViec(cau_hinh.FILE_SO_CONG_VIEC)
        self.bo_phan = {
            ma: BoPhan(self.client, ma, tt) for ma, tt in cau_hinh.BO_PHAN.items()
        }
        self.system = _tao_system_prompt(self.bo_phan)
        self.tools = self._tao_cong_cu()
        self.lich_su: list = []

    # ------------------------------------------------------------------ công cụ
    def _tao_cong_cu(self) -> list[dict]:
        ma_bo_phan = list(self.bo_phan)
        return [
            {
                "name": "giao_viec",
                "description": (
                    "Giao một nhiệm vụ cho một bộ phận. Bộ phận sẽ làm và trả về báo cáo "
                    "trong kết quả của công cụ này. Gọi nhiều lần cùng lúc để giao nhiều việc."
                ),
                "strict": True,
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "bo_phan": {
                            "type": "string",
                            "enum": ma_bo_phan,
                            "description": "Mã bộ phận nhận việc.",
                        },
                        "tieu_de": {"type": "string", "description": "Tiêu đề ngắn."},
                        "noi_dung": {
                            "type": "string",
                            "description": "Mô tả đầy đủ: mục tiêu, bối cảnh, đầu ra mong muốn, hạn chót.",
                        },
                        "uu_tien": {"type": "string", "enum": ["thap", "trung_binh", "cao", "khan_cap"]},
                    },
                    "required": ["bo_phan", "tieu_de", "noi_dung", "uu_tien"],
                    "additionalProperties": False,
                },
            },
            {
                "name": "xem_cong_viec",
                "description": "Xem danh sách công việc đã giao (id, bộ phận, tiêu đề, trạng thái).",
                "strict": True,
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "bo_phan": {
                            "type": "string",
                            "enum": ["tat_ca", *ma_bo_phan],
                            "description": "Lọc theo bộ phận, hoặc 'tat_ca'.",
                        }
                    },
                    "required": ["bo_phan"],
                    "additionalProperties": False,
                },
            },
            {
                "name": "xem_bao_cao",
                "description": "Xem toàn bộ nội dung và báo cáo của một công việc theo id.",
                "strict": True,
                "input_schema": {
                    "type": "object",
                    "properties": {"id": {"type": "integer"}},
                    "required": ["id"],
                    "additionalProperties": False,
                },
            },
        ]

    def _giao_viec(self, bo_phan: str, tieu_de: str, noi_dung: str, uu_tien: str) -> str:
        bp = self.bo_phan[bo_phan]
        viec = self.so.tao(bo_phan, tieu_de, noi_dung, uu_tien)
        self.bao_tien_do(f"  → Giao việc #{viec['id']} cho {bp.ten}: {tieu_de}")
        try:
            bao_cao = bp.thuc_hien(tieu_de, noi_dung, uu_tien)
        except Exception as e:  # lỗi của bộ phận được báo lại cho trợ lý, không làm sập chương trình
            self.so.cap_nhat(viec["id"], "loi", str(e))
            self.bao_tien_do(f"  ✗ Việc #{viec['id']} gặp lỗi: {e}")
            raise
        self.so.cap_nhat(viec["id"], "hoan_thanh", bao_cao)
        self.bao_tien_do(f"  ✓ {bp.ten} đã nộp báo cáo việc #{viec['id']}")
        return f"[Việc #{viec['id']} — {bp.ten}]\n{bao_cao}"

    def _xem_cong_viec(self, bo_phan: str) -> str:
        ds = self.so.danh_sach(None if bo_phan == "tat_ca" else bo_phan)
        if not ds:
            return "Chưa có công việc nào."
        tom_tat = [
            {k: v[k] for k in ("id", "thoi_gian_giao", "bo_phan", "tieu_de", "uu_tien", "trang_thai")}
            for v in ds
        ]
        return json.dumps(tom_tat, ensure_ascii=False, indent=1)

    def _xem_bao_cao(self, id: int) -> str:
        viec = self.so.lay(id)
        return json.dumps(viec, ensure_ascii=False, indent=1) if viec else f"Không có việc #{id}."

    def _chay_cong_cu(self, block) -> dict:
        ham = {
            "giao_viec": self._giao_viec,
            "xem_cong_viec": self._xem_cong_viec,
            "xem_bao_cao": self._xem_bao_cao,
        }.get(block.name)
        try:
            if ham is None:
                raise ValueError(f"Không có công cụ {block.name}")
            ket_qua = ham(**block.input)
            return {"type": "tool_result", "tool_use_id": block.id, "content": ket_qua}
        except Exception as e:
            return {
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": f"Lỗi: {e}",
                "is_error": True,
            }

    # ------------------------------------------------------------------ hội thoại
    def lam_moi(self) -> None:
        """Bắt đầu cuộc trò chuyện mới (sổ công việc vẫn giữ nguyên)."""
        self.lich_su = []

    def nhan_lenh(self, loi_giam_doc: str) -> str:
        """Nhận một yêu cầu của giám đốc, trả về câu trả lời cuối cùng của trợ lý."""
        moc = len(self.lich_su)
        self.lich_su.append({"role": "user", "content": loi_giam_doc})
        try:
            return self._vong_lap()
        except Exception:
            # Gặp lỗi giữa chừng thì bỏ lượt này, giữ lịch sử sạch để hỏi lại được.
            del self.lich_su[moc:]
            raise

    def _vong_lap(self) -> str:
        while True:
            response = self.client.beta.messages.create(
                model=cau_hinh.MODEL,
                max_tokens=16000,
                system=self.system,
                tools=self.tools,
                messages=self.lich_su,
                output_config={"effort": cau_hinh.EFFORT_TRO_LY},
                cache_control={"type": "ephemeral"},
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",
            )
            # Luôn giữ nguyên toàn bộ nội dung trả về trong lịch sử.
            self.lich_su.append({"role": "assistant", "content": response.content})

            if response.stop_reason == "refusal":
                return "Xin lỗi anh/chị, em không thể thực hiện yêu cầu này."

            if response.stop_reason == "pause_turn":
                continue

            if response.stop_reason != "tool_use":
                tra_loi = lay_van_ban(response)
                if response.stop_reason == "max_tokens":
                    tra_loi += "\n\n[Câu trả lời bị cắt vì quá dài.]"
                return tra_loi

            khoi_cong_cu = [b for b in response.content if b.type == "tool_use"]
            for b in response.content:
                if b.type == "text" and b.text.strip():
                    self.bao_tien_do(b.text.strip())
            # Các bộ phận làm việc song song; kết quả gửi lại trong MỘT tin nhắn.
            with ThreadPoolExecutor(max_workers=max(1, len(khoi_cong_cu))) as pool:
                ket_qua = list(pool.map(self._chay_cong_cu, khoi_cong_cu))
            self.lich_su.append({"role": "user", "content": ket_qua})
