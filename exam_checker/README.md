# exam-checker

使用了 python ，因为 python 相对小型灵活，适合做示例，且不是很懂 java 和 kotlin 的代码，所以只是做了一个示例。

更详细的来讲的话，应该是调用 ocr 模型对内容进行标注和提取然后如果对一些内容有特殊需求的话再添加大模型的使用即可。

从试卷图片中提取学生信息，将内容电子化，并以结构化方式呈现。

底层使用 **Claude claude-opus-4-5** 的视觉能力，通过 tool_use 强制输出结构化 JSON，再用 Rich 渲染为带颜色的终端面板。

---

## 前置要求

| 要求 | 说明 |
|------|------|
| Python | >= 3.12 |
| [uv](https://docs.astral.sh/uv/) | 包管理器，用于创建虚拟环境和运行项目 |
| Anthropic API Key | 需要有权访问 `claude-opus-4-5` 模型 |

### 安装 uv

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows（PowerShell）
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

---

## 安装

```bash
# 克隆或进入项目目录
cd exam_checker

# 安装依赖（uv 会自动创建 .venv）
uv sync
```

---

## 配置

设置 Anthropic API Key 为环境变量：

```bash
# macOS / Linux
export ANTHROPIC_API_KEY=sk-ant-...

# Windows CMD
set ANTHROPIC_API_KEY=sk-ant-...

# Windows PowerShell
$env:ANTHROPIC_API_KEY = "sk-ant-..."
```

---

## 使用

### 基本用法

```bash
uv run exam-checker path/to/exam.jpg
```

支持的图片格式：`jpg` / `jpeg` / `png` / `webp` / `gif`

### 输出 JSON

```bash
uv run exam-checker path/to/exam.jpg --json
```

原始结构化数据以 JSON 格式打印，方便管道处理或保存文件：

```bash
uv run exam-checker exam.png --json > result.json
```

### 查看帮助

```bash
uv run exam-checker --help
```

---

## 输出说明

终端默认以三个面板呈现结果：

**学生信息**
- 姓名、学号、班级、学校、考试日期、科目
- 总分 / 满分（若试卷可见）
- 其他识别到的附加信息

**题目详情**（表格）

| 列 | 说明 |
|----|------|
| 题号 | 如 `1`、`三`、`2a` |
| 题型 | 选择题 / 填空题 / 解答题 / 作文 等 |
| 题目 | 题干原文或摘要 |
| 作答 | 学生填写的答案 |
| 得分 | `实得 / 满分`，不可见则为空 |
| 批注 | 教师批改符号或文字说明 |

**整体评语**（若试卷有教师总评则显示）

---

## 项目结构

```
exam_checker/
├── pyproject.toml
└── src/
    └── exam_checker/
        ├── __init__.py
        ├── models.py      # Pydantic 数据模型（StudentInfo / Question / ExamResult）
        ├── extractor.py   # 调用 Claude Vision API，tool_use 提取结构化数据
        └── main.py        # Typer CLI 入口 + Rich 渲染
```

---

## 常见问题

**Q：识别结果不完整或有字段为空？**
图片分辨率过低、手写字迹模糊、或该字段在试卷上本就不可见时，Claude 会将对应字段留空，属于正常行为。提高图片清晰度可改善识别效果。

**Q：API 调用报错 `invalid_api_key`？**
检查 `ANTHROPIC_API_KEY` 是否正确设置，且该 Key 有访问 `claude-opus-4-5` 模型的权限。

**Q：Windows 终端中文显示乱码？**
在 PowerShell 或 CMD 中执行 `chcp 65001` 切换到 UTF-8 编码，或改用 Windows Terminal。
