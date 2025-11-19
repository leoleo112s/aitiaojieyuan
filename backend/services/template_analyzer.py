"""
模板分析服务 - 自动识别文档中潜在的占位符位置
"""
from docx import Document
from typing import List, Dict, Any, Tuple
import re
from pathlib import Path
from backend.config import settings
from backend.models.document import PlaceholderSuggestion


class TemplateAnalyzer:
    """模板分析器"""

    def __init__(self):
        self.placeholder_pattern = re.compile(
            rf"{re.escape(settings.PLACEHOLDER_START)}(.*?){re.escape(settings.PLACEHOLDER_END)}"
        )

        # 常见的需要替换的模式
        self.patterns = [
            # 标记类: {xx}
            (r"\{([^\}]+)\}", "已存在占位符", 0.95),
            # 下划线填空: ________
            (r"_{3,}", "下划线填空", 0.85),
            # 空括号: （  ）
            (r"[（(]\s{2,}[）)]", "空括号", 0.80),
            # 冒号后空白: 姓名：
            (r"(姓名|性别|电话|手机|联系电话|身份证|证件号|地址|单位|部门|职务|职称)[:：]\s{2,}", "标签后空白", 0.75),
            # 数字填空: ____人
            (r"_{2,}(人|元|个|次|年|月|日)", "数值单位填空", 0.70),
            # 年月日格式: ____年__月__日
            (r"_{2,}年\s*_{1,}月\s*_{1,}日", "日期填空", 0.85),
        ]

        # 字段名称映射
        self.field_mappings = {
            "姓名": "name",
            "性别": "gender",
            "电话": "phone",
            "手机": "mobile",
            "联系电话": "contact_number",
            "身份证": "identity_no",
            "证件号": "identity_no",
            "证件号码": "identity_no",
            "地址": "address",
            "户籍地址": "address",
            "居住地址": "residential_address",
            "单位": "organization",
            "部门": "department",
            "职务": "position",
            "职称": "title",
            "日期": "date",
            "来访人数": "number_of_visitors",
            "人数": "number_of_visitors",
            "内容": "content",
            "问题": "issue",
            "诉求": "demand",
            "备注": "remark",
        }

    def analyze_document(self, file_path: str) -> Dict[str, Any]:
        """
        分析Word文档，识别潜在的占位符位置

        Args:
            file_path: 文档路径

        Returns:
            分析结果
        """
        try:
            doc = Document(file_path)
            suggestions = []

            # 分析段落
            for para_idx, paragraph in enumerate(doc.paragraphs):
                para_suggestions = self._analyze_paragraph(paragraph, para_idx)
                suggestions.extend(para_suggestions)

            # 分析表格
            for table_idx, table in enumerate(doc.tables):
                table_suggestions = self._analyze_table(table, table_idx)
                suggestions.extend(table_suggestions)

            # 统计结果
            high_confidence = [s for s in suggestions if s.confidence >= 0.8]
            medium_confidence = [s for s in suggestions if 0.6 <= s.confidence < 0.8]

            return {
                "success": True,
                "total_suggestions": len(suggestions),
                "high_confidence": len(high_confidence),
                "medium_confidence": len(medium_confidence),
                "suggestions": suggestions,
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "suggestions": [],
            }

    def _analyze_paragraph(self, paragraph, para_idx: int) -> List[PlaceholderSuggestion]:
        """分析段落"""
        suggestions = []
        text = paragraph.text

        if not text.strip():
            return suggestions

        # 检查已存在的占位符
        existing_placeholders = self.placeholder_pattern.findall(text)
        for placeholder in existing_placeholders:
            suggestions.append(
                PlaceholderSuggestion(
                    text=f"{settings.PLACEHOLDER_START}{placeholder}{settings.PLACEHOLDER_END}",
                    suggested_placeholder=placeholder.strip(),
                    context=text[:100],
                    confidence=1.0,
                    location={
                        "type": "paragraph",
                        "index": para_idx,
                        "element": "text",
                    },
                )
            )

        # 应用其他模式匹配
        for pattern, description, confidence in self.patterns:
            matches = re.finditer(pattern, text)
            for match in matches:
                matched_text = match.group(0)
                suggested_name = self._suggest_placeholder_name(matched_text, text)

                suggestions.append(
                    PlaceholderSuggestion(
                        text=matched_text,
                        suggested_placeholder=suggested_name,
                        context=self._get_context(text, match.start(), match.end()),
                        confidence=confidence,
                        location={
                            "type": "paragraph",
                            "index": para_idx,
                            "start": match.start(),
                            "end": match.end(),
                            "pattern": description,
                        },
                    )
                )

        return suggestions

    def _analyze_table(self, table, table_idx: int) -> List[PlaceholderSuggestion]:
        """分析表格"""
        suggestions = []

        for row_idx, row in enumerate(table.rows):
            for col_idx, cell in enumerate(row.cells):
                text = cell.text.strip()

                if not text:
                    continue

                # 检查已存在的占位符
                existing_placeholders = self.placeholder_pattern.findall(text)
                for placeholder in existing_placeholders:
                    suggestions.append(
                        PlaceholderSuggestion(
                            text=f"{settings.PLACEHOLDER_START}{placeholder}{settings.PLACEHOLDER_END}",
                            suggested_placeholder=placeholder.strip(),
                            context=text,
                            confidence=1.0,
                            location={
                                "type": "table",
                                "table_index": table_idx,
                                "row": row_idx,
                                "col": col_idx,
                            },
                        )
                    )

                # 应用模式匹配
                for pattern, description, confidence in self.patterns:
                    matches = re.finditer(pattern, text)
                    for match in matches:
                        matched_text = match.group(0)
                        suggested_name = self._suggest_placeholder_name(matched_text, text)

                        suggestions.append(
                            PlaceholderSuggestion(
                                text=matched_text,
                                suggested_placeholder=suggested_name,
                                context=text,
                                confidence=confidence,
                                location={
                                    "type": "table",
                                    "table_index": table_idx,
                                    "row": row_idx,
                                    "col": col_idx,
                                    "pattern": description,
                                },
                            )
                        )

        return suggestions

    def _suggest_placeholder_name(self, matched_text: str, context: str) -> str:
        """根据匹配文本和上下文建议占位符名称"""
        # 检查上下文中是否包含已知字段名
        for field_name, placeholder in self.field_mappings.items():
            if field_name in context:
                return placeholder

        # 尝试从匹配文本提取有意义的名称
        # 如果是已存在的占位符，直接返回
        if matched_text.startswith("{") and matched_text.endswith("}"):
            return matched_text[1:-1].strip()

        # 根据匹配模式生成建议
        if "年" in matched_text and "月" in matched_text:
            return "date"
        elif matched_text.endswith("人"):
            return "number"
        elif matched_text.endswith("元"):
            return "amount"

        # 默认返回通用占位符
        return "field"

    def _get_context(self, text: str, start: int, end: int, window: int = 30) -> str:
        """获取匹配文本的上下文"""
        context_start = max(0, start - window)
        context_end = min(len(text), end + window)

        context = text[context_start:context_end]
        if context_start > 0:
            context = "..." + context
        if context_end < len(text):
            context = context + "..."

        return context

    def convert_to_template(
        self, file_path: str, replacements: List[Dict[str, Any]], output_path: str
    ) -> bool:
        """
        将建议的位置转换为实际的占位符

        Args:
            file_path: 原始文档路径
            replacements: 替换列表，每项包含location和placeholder_name
            output_path: 输出路径

        Returns:
            是否成功
        """
        try:
            doc = Document(file_path)

            for replacement in replacements:
                location = replacement["location"]
                placeholder_name = replacement["placeholder_name"]
                original_text = replacement.get("original_text", "")

                if location["type"] == "paragraph":
                    para = doc.paragraphs[location["index"]]
                    para.text = para.text.replace(
                        original_text,
                        f"{settings.PLACEHOLDER_START}{placeholder_name}{settings.PLACEHOLDER_END}",
                    )

                elif location["type"] == "table":
                    table = doc.tables[location["table_index"]]
                    cell = table.rows[location["row"]].cells[location["col"]]
                    cell.text = cell.text.replace(
                        original_text,
                        f"{settings.PLACEHOLDER_START}{placeholder_name}{settings.PLACEHOLDER_END}",
                    )

            doc.save(output_path)
            return True

        except Exception as e:
            print(f"Error converting template: {e}")
            return False
