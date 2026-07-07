from process_cards.services.llm_client import MockLLMClient
from process_cards.rules.complex_keywords import build_complex_alerts
from process_cards.schemas import ProcessCardContent


class ProcessCardGenerator:
    def __init__(self, llm_client=None):
        self.llm_client = llm_client or MockLLMClient()

    def generate(self, process_card):
        payload = self._build_payload(process_card)
        return self.generate_from_payload(payload)

    def generate_from_payload(self, payload):
        raw_content = self.llm_client.generate_process_card(payload)
        return ProcessCardContent.model_validate(raw_content).model_dump(mode="json")

    def _build_payload(self, process_card):
        reference_context = []
        for knowledge_file in process_card.reference_files.all():
            content = (knowledge_file.parsed_text or "").strip()
            snippet = content[:800] if content else "待确认"
            reference_context.append(
                {
                    "name": knowledge_file.name,
                    "category": knowledge_file.category,
                    "content_snippet": snippet,
                }
            )

        combined_text = " ".join(
            [
                process_card.feature_description or "",
                process_card.surface_requirement or "",
                process_card.special_requirement or "",
                " ".join(item["content_snippet"] for item in reference_context),
            ]
        ).lower()

        complexity_alerts = build_complex_alerts(combined_text)

        return {
            "part_name": self._safe_value(process_card.part_name),
            "drawing_no": self._safe_value(process_card.drawing_no),
            "material": self._safe_value(process_card.material),
            "blank_size": self._safe_value(process_card.blank_size),
            "finished_size": self._safe_value(process_card.finished_size),
            "quantity": process_card.quantity or "待确认",
            "part_type": self._safe_value(process_card.part_type),
            "feature_description": self._safe_value(process_card.feature_description),
            "features": process_card.features or [],
            "precision_requirement": self._safe_value(
                process_card.precision_requirement
            ),
            "surface_requirement": self._safe_value(process_card.surface_requirement),
            "special_requirement": self._safe_value(process_card.special_requirement),
            "template_name": process_card.template.name
            if process_card.template
            else "待确认",
            "reference_context": reference_context,
            "complexity_alerts": complexity_alerts,
        }

    @staticmethod
    def _safe_value(value):
        return value if value not in (None, "") else "待确认"
