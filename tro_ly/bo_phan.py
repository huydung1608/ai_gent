"""Agent của một bộ phận: nhận nhiệm vụ từ trợ lý, trả về báo cáo."""

import anthropic

from . import cau_hinh


def lay_van_ban(response) -> str:
    """Ghép các khối text trong câu trả lời của Claude."""
    return "\n".join(b.text for b in response.content if b.type == "text").strip()


class BoPhan:
    def __init__(self, client: anthropic.Anthropic, ma: str, thong_tin: dict):
        self.client = client
        self.ma = ma
        self.ten = thong_tin["ten"]
        self.mo_ta = thong_tin["mo_ta"]
        self.huong_dan = thong_tin["huong_dan"]

    def thuc_hien(self, tieu_de: str, noi_dung: str, uu_tien: str) -> str:
        """Làm một nhiệm vụ và trả về báo cáo (văn bản)."""
        yeu_cau = (
            f"NHIỆM VỤ TỪ TRỢ LÝ GIÁM ĐỐC\n"
            f"Tiêu đề: {tieu_de}\n"
            f"Mức ưu tiên: {uu_tien}\n\n"
            f"Nội dung chi tiết:\n{noi_dung}"
        )
        response = self.client.beta.messages.create(
            model=cau_hinh.MODEL,
            max_tokens=16000,
            system=self.huong_dan,
            messages=[{"role": "user", "content": yeu_cau}],
            output_config={"effort": cau_hinh.EFFORT_BO_PHAN},
            # Nếu model từ chối vì lý do an toàn, API tự chuyển sang model dự phòng.
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        )

        if response.stop_reason == "refusal":
            ly_do = response.stop_details.explanation if response.stop_details else ""
            raise RuntimeError(f"{self.ten} từ chối nhiệm vụ. {ly_do}".strip())

        bao_cao = lay_van_ban(response)
        if response.stop_reason == "max_tokens":
            bao_cao += "\n\n[Lưu ý: báo cáo bị cắt vì quá dài.]"
        return bao_cao or "(Bộ phận không trả về nội dung.)"
