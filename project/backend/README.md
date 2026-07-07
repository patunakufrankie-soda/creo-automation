# mold_process_platform MVP Backend

## 项目说明

本项目是“模具工序卡 AI 辅助生成平台”的 Django 后端 MVP，仅提供 API，不包含前端页面。

## 技术栈

- Django
- Django REST Framework
- PostgreSQL
- 本地 media 文件存储
- python-docx
- openpyxl
- PyMuPDF
- python-dotenv
- psycopg2-binary

## 端口分配

- 后端服务端口：`2001`
- 前端服务端口：`1001`

当前仓库未发现其他项目 `README.md` 端口登记记录，因此本次使用以上端口。

## 数据库连接信息

请在 `.env` 中配置：`DB_NAME`、`DB_USER`、`DB_PASSWORD`、`DB_HOST`、`DB_PORT`。

## PostgreSQL 建库命令

```bash
createdb -U postgres mold_process_platform
```

或：

```bash
psql -U postgres -h 127.0.0.1 -p 5432
CREATE DATABASE mold_process_platform;
\q
```

## 使用 uv 安装依赖

```bash
uv sync
```

`uv sync` 会自动创建 `.venv` 并安装锁定依赖。

依赖锁文件为 `uv.lock`，后续新增或升级依赖请使用 `uv add`、`uv remove`、`uv lock`。

## 环境变量

```bash
cp .env.example .env
```

多人使用或部署环境建议至少配置：

```bash
DJANGO_DEBUG=False
DJANGO_SECRET_KEY=your-production-secret
DJANGO_ALLOWED_HOSTS=api.example.com,127.0.0.1
DJANGO_CSRF_TRUSTED_ORIGINS=https://api.example.com
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
SECURE_SSL_REDIRECT=True
DB_ENGINE=django.db.backends.postgresql
```

本地或 CI 如需跳过 PostgreSQL，可临时使用 SQLite：

```bash
DB_ENGINE=django.db.backends.sqlite3 DB_NAME=:memory: uv run python manage.py test process_cards
```

如需手动进入虚拟环境：

```bash
source .venv/bin/activate
```

## 执行迁移

```bash
uv run python manage.py makemigrations
uv run python manage.py migrate
```

## 启动服务

```bash
uv run python manage.py runserver 0.0.0.0:2001
```

## 测试与检查

```bash
uv run python manage.py check
uv run python manage.py test process_cards
```

当前 AI 生成仍使用 mock 客户端。后续接入 PydanticAI 时，可从
`process_cards/services/pydantic_ai_client.py` 开始，把 Agent 的结构化输出对齐到
`process_cards/schemas/ProcessCardContent`。

## curl 测试示例

```bash
curl -X POST http://127.0.0.1:2001/api/templates/ \
  -F "name=标准模板" \
  -F "template_type=word" \
  -F "description=MVP 默认模板" \
  -F "file=@/absolute/path/template.docx"
```

```bash
curl -X POST http://127.0.0.1:2001/api/knowledge-files/ \
  -F "name=旧工序卡样例" \
  -F "category=legacy_card" \
  -F "file=@/absolute/path/process_card.pdf"
```

```bash
curl -X POST http://127.0.0.1:2001/api/process-cards/ \
  -H "Content-Type: application/json" \
  -d '{
    "part_name": "前模仁",
    "drawing_no": "DWG-2026-001",
    "material": "NAK80",
    "blank_size": "120x80x40",
    "finished_size": "待确认",
    "quantity": 1,
    "part_type": "模仁",
    "feature_description": "含深腔、R角清根、局部曲面",
    "precision_requirement": "关键配合尺寸待确认",
    "surface_requirement": "外观面需确认放电或精铣",
    "special_requirement": "CAM 刀路清单已上传",
    "reference_files": [1]
  }'
```

```bash
curl -X POST http://127.0.0.1:2001/api/process-cards/1/generate/
```

```bash
curl http://127.0.0.1:2001/api/process-cards/1/export-word/
```

```bash
curl http://127.0.0.1:2001/api/process-cards/1/export-excel/
```
