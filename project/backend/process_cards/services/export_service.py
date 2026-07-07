from pathlib import Path
from uuid import uuid4

from django.conf import settings
from docx import Document
from openpyxl import Workbook

from process_cards.schemas import ProcessCardContent


class ExportService:
    def export_word(self, process_card):
        content = self._resolve_content(process_card)
        export_dir = Path(settings.MEDIA_ROOT) / "exports"
        export_dir.mkdir(parents=True, exist_ok=True)

        filename = f"process_card_{process_card.id}_{uuid4().hex[:8]}.docx"
        file_path = export_dir / filename

        document = Document()
        document.add_heading("模具工序卡", level=1)
        summary = content.get("summary", {})
        document.add_paragraph(f"零件名称：{summary.get('part_name', '待确认')}")
        document.add_paragraph(f"图号：{summary.get('drawing_no', '待确认')}")
        document.add_paragraph(f"材料：{summary.get('material', '待确认')}")
        document.add_paragraph(f"毛坯尺寸：{summary.get('blank_size', '待确认')}")
        document.add_paragraph(f"成品尺寸：{summary.get('finished_size', '待确认')}")
        document.add_paragraph(f"数量：{summary.get('quantity', '待确认')}")
        document.add_paragraph(f"说明：{summary.get('notice', '待确认')}")

        document.add_heading("工序明细", level=2)
        for process in content.get("processes", []):
            document.add_paragraph(
                f"工序号：{process.get('process_no', '待确认')} | 工序名称：{process.get('process_name', '待确认')}"
            )
            document.add_paragraph(f"设备：{process.get('equipment', '待确认')}")
            document.add_paragraph(f"夹具：{process.get('fixture', '待确认')}")
            document.add_paragraph(f"刀具：{process.get('tool', '待确认')}")
            document.add_paragraph(
                f"加工内容：{process.get('machining_content', '待确认')}"
            )
            document.add_paragraph(
                f"检验要求：{process.get('inspection_requirement', '待确认')}"
            )
            document.add_paragraph(f"备注：{process.get('remark', '待确认')}")

        document.save(file_path)
        return self._build_url(filename)

    def export_excel(self, process_card):
        content = self._resolve_content(process_card)
        export_dir = Path(settings.MEDIA_ROOT) / "exports"
        export_dir.mkdir(parents=True, exist_ok=True)

        filename = f"process_card_{process_card.id}_{uuid4().hex[:8]}.xlsx"
        file_path = export_dir / filename

        workbook = Workbook()
        worksheet = workbook.active
        worksheet.title = "Process Card"

        summary = content.get("summary", {})
        worksheet.append(["零件名称", summary.get("part_name", "待确认")])
        worksheet.append(["图号", summary.get("drawing_no", "待确认")])
        worksheet.append(["材料", summary.get("material", "待确认")])
        worksheet.append(["毛坯尺寸", summary.get("blank_size", "待确认")])
        worksheet.append(["成品尺寸", summary.get("finished_size", "待确认")])
        worksheet.append(["数量", summary.get("quantity", "待确认")])
        worksheet.append(["说明", summary.get("notice", "待确认")])
        worksheet.append([])
        worksheet.append(
            [
                "process_no",
                "process_name",
                "equipment",
                "fixture",
                "tool",
                "machining_content",
                "inspection_requirement",
                "remark",
            ]
        )

        for process in content.get("processes", []):
            worksheet.append(
                [
                    process.get("process_no", "待确认"),
                    process.get("process_name", "待确认"),
                    process.get("equipment", "待确认"),
                    process.get("fixture", "待确认"),
                    process.get("tool", "待确认"),
                    process.get("machining_content", "待确认"),
                    process.get("inspection_requirement", "待确认"),
                    process.get("remark", "待确认"),
                ]
            )

        workbook.save(file_path)
        return self._build_url(filename)

    @staticmethod
    def _resolve_content(process_card):
        if process_card.final_content:
            content = process_card.final_content
        else:
            content = process_card.generated_content or {"summary": {}, "processes": []}
        return ProcessCardContent.model_validate(content).model_dump(mode="json")

    @staticmethod
    def _build_url(filename):
        return f"{settings.MEDIA_URL}exports/{filename}"
