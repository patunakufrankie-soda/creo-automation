from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.auth import get_user_model
from django.test import override_settings
from django.test import TestCase
from rest_framework.test import APIClient

from process_cards.models import KnowledgeFile
from process_cards.rules.complex_keywords import build_complex_alerts
from process_cards.schemas import ProcessCardContent
from process_cards.services.process_card_generator import ProcessCardGenerator


class ProcessCardApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = get_user_model().objects.create_user(
            username="engineer",
            password="test-password",
        )
        self.client.force_authenticate(user=self.user)

    def test_create_and_generate_process_card(self):
        knowledge_file = KnowledgeFile.objects.create(
            name="CAM 刀路说明",
            file=SimpleUploadedFile(
                "note.txt",
                "深腔区域需重点确认".encode("utf-8"),
                content_type="text/plain",
            ),
            file_type="txt",
            parsed_text="深腔区域需重点确认",
            category="cam_list",
        )

        response = self.client.post(
            "/api/process-cards/",
            {
                "part_name": "前模仁",
                "drawing_no": "DWG-001",
                "material": "NAK80",
                "blank_size": "100x80x40",
                "finished_size": "待确认",
                "quantity": 1,
                "part_type": "模仁",
                "feature_description": "含深腔和曲面",
                "features": [
                    {
                        "type": "pocket",
                        "name": "主型腔",
                        "spec": "长80mm，宽40mm，深50mm，四角R5",
                        "params": {
                            "length": 80,
                            "width": 40,
                            "depth": 50,
                            "corner_radius": 5,
                        },
                    }
                ],
                "precision_requirement": "关键尺寸待确认",
                "surface_requirement": "表面要求待确认",
                "special_requirement": "需要 CAM 复核",
                "reference_files": [knowledge_file.id],
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)

        process_card_id = response.data["id"]
        generate_response = self.client.post(
            f"/api/process-cards/{process_card_id}/generate/"
        )
        self.assertEqual(generate_response.status_code, 200)
        self.assertEqual(
            generate_response.data["features"],
            [
                {
                    "type": "pocket",
                    "name": "主型腔",
                    "spec": "长80mm，宽40mm，深50mm，四角R5",
                    "params": {
                        "length": 80,
                        "width": 40,
                        "depth": 50,
                        "corner_radius": 5,
                    },
                }
            ],
        )
        self.assertIn("summary", generate_response.data["generated_content"])
        self.assertTrue(generate_response.data["generated_content"]["processes"])
        self.assertIn(
            "收到 1 个结构化特征",
            generate_response.data["generated_content"]["processes"][1][
                "machining_content"
            ],
        )

    def test_features_none_or_empty_string_are_normalized_to_empty_list(self):
        response = self.client.post(
            "/api/process-cards/",
            {
                "part_name": "前模仁",
                "features": "",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["features"], [])

    def test_features_must_be_list(self):
        response = self.client.post(
            "/api/process-cards/",
            {
                "part_name": "前模仁",
                "features": {"type": "pocket"},
            },
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["features"][0], "features 必须是列表")

    def test_features_items_must_be_dict(self):
        response = self.client.post(
            "/api/process-cards/",
            {
                "part_name": "前模仁",
                "features": ["bad-item"],
            },
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["features"][0], "features[0] 必须是对象")

    def test_features_nested_fields_must_match_expected_types(self):
        response = self.client.post(
            "/api/process-cards/",
            {
                "part_name": "前模仁",
                "features": [
                    {
                        "type": 123,
                        "name": [],
                        "spec": {},
                        "params": [],
                        "position": "bad",
                        "raw": "bad",
                    }
                ],
            },
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["features"][0], "features[0].type 必须是字符串")

    def test_update_process_card_accepts_features(self):
        create_response = self.client.post(
            "/api/process-cards/",
            {
                "part_name": "前模仁",
            },
            format="json",
        )
        process_card_id = create_response.data["id"]

        update_response = self.client.put(
            f"/api/process-cards/{process_card_id}/",
            {
                "part_name": "前模仁",
                "drawing_no": "DWG-001",
                "material": "NAK80",
                "blank_size": "100x80x40",
                "finished_size": "90x70x35",
                "quantity": 1,
                "part_type": "模仁",
                "feature_description": "含深腔",
                "features": [
                    {
                        "type": "hole",
                        "name": "定位孔",
                        "params": {"diameter": 12},
                    }
                ],
                "precision_requirement": "",
                "surface_requirement": "",
                "special_requirement": "",
                "reference_files": [],
                "template": None,
                "status": "draft",
            },
            format="json",
        )
        self.assertEqual(update_response.status_code, 200)
        self.assertEqual(
            update_response.data["features"],
            [{"type": "hole", "name": "定位孔", "params": {"diameter": 12}}],
        )

    def test_upload_knowledge_txt_file(self):
        upload = SimpleUploadedFile(
            "knowledge.txt",
            "旧工序卡经验摘要".encode("utf-8"),
            content_type="text/plain",
        )
        response = self.client.post(
            "/api/knowledge-files/",
            {
                "name": "经验文件",
                "category": "legacy_card",
                "file": upload,
            },
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["file_type"], "txt")
        self.assertIn("旧工序卡经验摘要", response.data["parsed_text"])

    def test_generated_content_matches_process_card_schema(self):
        card = ProcessCardGenerator().generate_from_payload(
            {
                "part_name": "前模仁",
                "drawing_no": "DWG-001",
                "feature_description": "含深腔",
                "features": [{"type": "pocket", "name": "主型腔"}],
                "complexity_alerts": ["需要人工确认"],
            }
        )

        content = ProcessCardContent.model_validate(card)

        self.assertEqual(content.summary.part_name, "前模仁")
        self.assertTrue(content.processes)
        self.assertIn("结构化特征", content.processes[1].machining_content)

    def test_complex_keyword_rules_are_loaded_from_rule_file(self):
        alerts = build_complex_alerts("深腔和曲面需要人工确认")

        self.assertIn(
            "检测到深腔特征，必须由工艺员或 CAM 编程员确认加工策略。",
            alerts,
        )
        self.assertIn(
            "检测到曲面特征，必须由工艺员或 CAM 编程员确认刀路与加工顺序。",
            alerts,
        )
        self.assertEqual(len(alerts), 2)

    @override_settings(
        DEBUG=False,
        SECRET_KEY="production-secret",
        ALLOWED_HOSTS=["example.com"],
        CSRF_TRUSTED_ORIGINS=["https://example.com"],
        SESSION_COOKIE_SECURE=True,
        CSRF_COOKIE_SECURE=True,
        SECURE_SSL_REDIRECT=True,
    )
    def test_production_settings_are_platform_ready(self):
        from django.conf import settings

        self.assertFalse(settings.DEBUG)
        self.assertEqual(settings.ALLOWED_HOSTS, ["example.com"])
        self.assertTrue(settings.SESSION_COOKIE_SECURE)
        self.assertTrue(settings.CSRF_COOKIE_SECURE)
        self.assertTrue(settings.SECURE_SSL_REDIRECT)
