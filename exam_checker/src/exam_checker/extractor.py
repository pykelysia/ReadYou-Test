import base64
import os
from pathlib import Path

import anthropic

from .models import ExamResult, Question, StudentInfo


def extract_from_image(image_path: str) -> ExamResult:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError("请设置环境变量 ANTHROPIC_API_KEY")

    path = Path(image_path)
    if not path.exists():
        raise FileNotFoundError(f"图片文件不存在: {image_path}")

    suffix = path.suffix.lower()
    media_type_map = {
        ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
        ".png": "image/png", ".gif": "image/gif", ".webp": "image/webp",
    }
    media_type = media_type_map.get(suffix, "image/jpeg")
    image_data = base64.standard_b64encode(path.read_bytes()).decode("utf-8")

    client = anthropic.Anthropic(api_key=api_key)
    response = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=4096,
        tools=[_TOOL_SCHEMA],
        tool_choice={"type": "tool", "name": "extract_exam"},
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "image", "source": {"type": "base64", "media_type": media_type, "data": image_data}},
                    {
                        "type": "text",
                        "text": (
                            "请仔细分析这张试卷图片，提取所有可见信息：\n"
                            "1. 学生信息（姓名、学号、班级、学校、日期、科目等）\n"
                            "2. 所有题目（题号、题型、题目内容、学生作答、得分、满分、批注）\n"
                            "3. 总分和整体评语\n"
                            "尽量还原原文，无法识别的字段留空字符串。"
                        ),
                    },
                ],
            }
        ],
    )

    tool_use = next(b for b in response.content if b.type == "tool_use")
    data = tool_use.input
    return ExamResult(
        student=StudentInfo(**data["student"]),
        questions=[Question(**q) for q in data["questions"]],
        total_score=data.get("total_score", ""),
        max_total_score=data.get("max_total_score", ""),
        overall_remarks=data.get("overall_remarks", ""),
    )


_TOOL_SCHEMA = {
    "name": "extract_exam",
    "description": "从试卷图片中提取结构化信息",
    "input_schema": {
        "type": "object",
        "properties": {
            "student": {
                "type": "object",
                "description": "学生信息",
                "properties": {
                    "name": {"type": "string"},
                    "student_id": {"type": "string"},
                    "class_name": {"type": "string"},
                    "school": {"type": "string"},
                    "date": {"type": "string"},
                    "subject": {"type": "string"},
                    "extra": {
                        "type": "object",
                        "additionalProperties": {"type": "string"},
                    },
                },
                "required": ["name", "student_id", "class_name", "school", "date", "subject", "extra"],
            },
            "questions": {
                "type": "array",
                "description": "所有题目列表",
                "items": {
                    "type": "object",
                    "properties": {
                        "number": {"type": "string"},
                        "type": {"type": "string"},
                        "content": {"type": "string"},
                        "answer": {"type": "string"},
                        "score": {"type": "string"},
                        "max_score": {"type": "string"},
                        "remarks": {"type": "string"},
                    },
                    "required": ["number", "type", "content", "answer", "score", "max_score", "remarks"],
                },
            },
            "total_score": {"type": "string"},
            "max_total_score": {"type": "string"},
            "overall_remarks": {"type": "string"},
        },
        "required": ["student", "questions", "total_score", "max_total_score", "overall_remarks"],
    },
}
