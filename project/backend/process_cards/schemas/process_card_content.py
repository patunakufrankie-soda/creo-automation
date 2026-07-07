from dataclasses import asdict, dataclass, field

class SchemaValidationError(ValueError):
    pass


@dataclass
class ProcessCardSummary:
    part_name: str = "待确认"
    drawing_no: str = "待确认"
    material: str = "待确认"
    blank_size: str = "待确认"
    finished_size: str = "待确认"
    quantity: int | str = "待确认"
    notice: str = "AI 仅负责生成工序卡初稿，最终内容必须由工艺员审核确认。"


@dataclass
class ProcessCardProcess:
    process_no: str
    process_name: str
    equipment: str = "待确认"
    fixture: str = "待确认"
    tool: str = "待确认"
    machining_content: str = "待确认"
    inspection_requirement: str = "待确认"
    remark: str = "待确认"


@dataclass
class ProcessCardContent:
    """
    Structured output contract for process cards.

    This intentionally keeps Pydantic-style method names so you can later
    replace these dataclasses with Pydantic models and use the same shape as a
    PydanticAI Agent output type.
    """

    summary: ProcessCardSummary = field(default_factory=ProcessCardSummary)
    processes: list[ProcessCardProcess] = field(default_factory=list)

    @classmethod
    def model_validate(cls, value):
        if isinstance(value, cls):
            return value
        if not isinstance(value, dict):
            raise SchemaValidationError("Process card content must be a dict.")

        allowed_keys = {"summary", "processes"}
        extra_keys = set(value) - allowed_keys
        if extra_keys:
            raise SchemaValidationError(f"Unexpected content fields: {sorted(extra_keys)}")

        summary = _validate_dataclass(
            ProcessCardSummary,
            value.get("summary", {}),
            required_fields=set(),
        )
        processes_data = value.get("processes", [])
        if not isinstance(processes_data, list):
            raise SchemaValidationError("processes must be a list.")

        processes = [
            _validate_dataclass(
                ProcessCardProcess,
                process,
                required_fields={"process_no", "process_name"},
            )
            for process in processes_data
        ]
        return cls(summary=summary, processes=processes)

    def model_dump(self, mode="python"):
        return asdict(self)


def _validate_dataclass(model_cls, value, required_fields):
    if isinstance(value, model_cls):
        return value
    if not isinstance(value, dict):
        raise SchemaValidationError(f"{model_cls.__name__} must be a dict.")

    field_names = set(model_cls.__dataclass_fields__)
    extra_keys = set(value) - field_names
    if extra_keys:
        raise SchemaValidationError(
            f"Unexpected {model_cls.__name__} fields: {sorted(extra_keys)}"
        )

    missing_keys = required_fields - set(value)
    if missing_keys:
        raise SchemaValidationError(
            f"Missing {model_cls.__name__} fields: {sorted(missing_keys)}"
        )

    return model_cls(**value)
