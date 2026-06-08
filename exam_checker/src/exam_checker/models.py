from pydantic import BaseModel, Field


class StudentInfo(BaseModel):
    name: str = Field(default="", description="学生姓名")
    student_id: str = Field(default="", description="学号")
    class_name: str = Field(default="", description="班级")
    school: str = Field(default="", description="学校")
    date: str = Field(default="", description="考试日期")
    subject: str = Field(default="", description="考试科目")
    extra: dict[str, str] = Field(default_factory=dict, description="其他识别到的学生信息")


class Question(BaseModel):
    number: str = Field(description="题号，如 '1', '2a', '三'")
    type: str = Field(default="", description="题型，如 选择题/填空题/解答题/作文 等")
    content: str = Field(default="", description="题目原文或摘要")
    answer: str = Field(default="", description="学生作答内容")
    score: str = Field(default="", description="该题得分，若不可见则为空")
    max_score: str = Field(default="", description="该题满分，若不可见则为空")
    remarks: str = Field(default="", description="批改备注、批注或圈画说明")


class ExamResult(BaseModel):
    student: StudentInfo
    questions: list[Question]
    total_score: str = Field(default="", description="总分，若不可见则为空")
    max_total_score: str = Field(default="", description="总满分，若不可见则为空")
    overall_remarks: str = Field(default="", description="整体批注或评语")
