class MockLLMClient:
    def generate_process_card(self, payload):
        part_name = payload.get("part_name") or "待确认"
        drawing_no = payload.get("drawing_no") or "待确认"
        feature_description = payload.get("feature_description") or "待确认"
        features = payload.get("features") or []
        complexity_alerts = payload.get("complexity_alerts", [])
        feature_types = [
            str(feature.get("type")).strip()
            for feature in features
            if isinstance(feature, dict) and feature.get("type")
        ]
        feature_names = [
            str(feature.get("name")).strip()
            for feature in features
            if isinstance(feature, dict) and feature.get("name")
        ]
        feature_summary = f"收到 {len(features)} 个结构化特征"
        if feature_types:
            feature_summary += f"，类型包括：{'、'.join(feature_types[:3])}"
        if feature_names:
            feature_summary += f"，示例特征：{'、'.join(feature_names[:2])}"
        feature_summary += "。"

        processes = [
            {
                "process_no": "10",
                "process_name": "备料与来料确认",
                "equipment": "锯床或备料设备（待确认）",
                "fixture": "常规装夹（待确认）", 
                "tool": "待确认",
                "machining_content": "依据图纸、毛坯和材料信息核对来料，确认基准与加工余量，未提供信息填待确认。",
                "inspection_requirement": "核对材料、外形尺寸、图号和数量，缺失项由工艺员确认。",
                "remark": "AI 仅生成初稿，最终需工艺员审核。",
            },
            {
                "process_no": "20",
                "process_name": "粗加工",
                "equipment": "CNC 加工中心（型号待确认）",
                "fixture": "压板或虎钳装夹（待确认）",
                "tool": "待确认",
                "machining_content": f"针对零件 {part_name} 的主要外形和基准面进行粗加工，结合特征描述：{feature_description}。{feature_summary}",
                "inspection_requirement": "保留合理余量，具体余量值待确认。",
                "remark": "不得编造具体刀具参数、加工时间或 NC 程序名。",
            },
            {
                "process_no": "30",
                "process_name": "半精/精加工",
                "equipment": "CNC 加工中心或高速机（待确认）",
                "fixture": "按基准重复装夹（待确认）",
                "tool": "待确认",
                "machining_content": "依据图纸要求完成关键轮廓、配合面、型腔或曲面相关加工，所有未提供尺寸和公差统一标记待确认。",
                "inspection_requirement": f"按图号 {drawing_no} 复核关键尺寸与表面要求，图纸未明确的内容不得编造。",
                "remark": "复杂区域由工艺员或 CAM 编程员确认。",
            },
            {
                "process_no": "40",
                "process_name": "自检与送检",
                "equipment": "常规量检具（待确认）",
                "fixture": "不适用",
                "tool": "不适用",
                "machining_content": "整理加工结果，输出工序卡初稿并提交工艺员审核确认。",
                "inspection_requirement": "重点复核基准、配合尺寸、表面质量和特殊要求。",
                "remark": "审核确认后方可作为正式工序卡使用。",
            },
        ]

        if complexity_alerts:
            processes.append(
                {
                    "process_no": "50",
                    "process_name": "复杂特征确认",
                    "equipment": "待确认",
                    "fixture": "待确认",
                    "tool": "待确认",
                    "machining_content": "针对复杂模具特征进行专项评估和补充工艺确认。",
                    "inspection_requirement": "需人工确认风险点与加工策略。",
                    "remark": "；".join(complexity_alerts),
                }
            )

        return {
            "summary": {
                "part_name": part_name,
                "drawing_no": drawing_no,
                "material": payload.get("material") or "待确认",
                "blank_size": payload.get("blank_size") or "待确认",
                "finished_size": payload.get("finished_size") or "待确认",
                "quantity": payload.get("quantity") or "待确认",
                "notice": "AI 仅负责生成工序卡初稿，最终内容必须由工艺员审核确认。",
            },
            "processes": processes,
        }
