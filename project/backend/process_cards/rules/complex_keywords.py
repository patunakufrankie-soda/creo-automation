COMPLEX_KEYWORD_RULES = [
    {
        "keyword": "深腔",
        "message": "检测到深腔特征，必须由工艺员或 CAM 编程员确认加工策略。",
    },
    {
        "keyword": "曲面",
        "message": "检测到曲面特征，必须由工艺员或 CAM 编程员确认刀路与加工顺序。",
    },
    {
        "keyword": "清角",
        "message": "检测到清角特征，必须由工艺员或 CAM 编程员确认刀具与残料处理方式。",
    },
    {
        "keyword": "edm",
        "message": "检测到 EDM 相关内容，必须由工艺员确认电极与放电方案。",
    },
    {
        "keyword": "放电",
        "message": "检测到放电相关内容，必须由工艺员确认电极与放电方案。",
    },
    {
        "keyword": "复杂模具",
        "message": "检测到复杂模具描述，必须由工艺员确认关键工艺安排。",
    },
]


def build_complex_alerts(text):
    normalized_text = (text or "").lower()
    return [
        rule["message"]
        for rule in COMPLEX_KEYWORD_RULES
        if rule["keyword"].lower() in normalized_text
    ]
