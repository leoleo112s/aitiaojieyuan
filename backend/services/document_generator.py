"""
文档生成服务 - 填充数据到模板并生成文档
"""
from docx import Document
from typing import Dict, Any
import re
from pathlib import Path
from datetime import datetime
from backend.config import settings


class DocumentGenerator:
    """文档生成器 - 完美保留格式的数据填充"""

    def __init__(self):
        self.placeholder_pattern = re.compile(
            rf"{re.escape(settings.PLACEHOLDER_START)}(.*?){re.escape(settings.PLACEHOLDER_END)}"
        )

    def generate_document(
        self, template_path: str, data: Dict[str, Any], output_path: str
    ) -> Dict[str, Any]:
        """
        生成文档

        Args:
            template_path: 模板文件路径
            data: 填充数据
            output_path: 输出文件路径

        Returns:
            生成结果
        """
        try:
            # 加载模板
            doc = Document(template_path)

            # 填充段落
            replaced_count = 0
            replaced_count += self._fill_paragraphs(doc.paragraphs, data)

            # 填充表格
            for table in doc.tables:
                replaced_count += self._fill_table(table, data)

            # 填充页眉
            for section in doc.sections:
                if section.header:
                    replaced_count += self._fill_paragraphs(section.header.paragraphs, data)

            # 填充页脚
            for section in doc.sections:
                if section.footer:
                    replaced_count += self._fill_paragraphs(section.footer.paragraphs, data)

            # 保存文档
            doc.save(output_path)

            return {
                "success": True,
                "message": f"文档生成成功，共替换 {replaced_count} 个占位符",
                "file_path": output_path,
                "replaced_count": replaced_count,
            }

        except Exception as e:
            return {
                "success": False,
                "message": f"文档生成失败: {str(e)}",
                "error": str(e),
            }

    def _fill_paragraphs(self, paragraphs, data: Dict[str, Any]) -> int:
        """
        填充段落中的占位符（保留格式）

        Args:
            paragraphs: 段落列表
            data: 填充数据

        Returns:
            替换数量
        """
        replaced_count = 0

        for paragraph in paragraphs:
            # 检查段落文本中是否包含占位符
            if not self.placeholder_pattern.search(paragraph.text):
                continue

            # 保留原始格式的替换策略
            # 遍历段落中的所有runs（保留格式的最小单位）
            full_text = ""
            run_positions = []  # 记录每个run的起始和结束位置

            for run in paragraph.runs:
                start_pos = len(full_text)
                full_text += run.text
                end_pos = len(full_text)
                run_positions.append({"run": run, "start": start_pos, "end": end_pos})

            # 查找所有占位符
            new_text = full_text
            for placeholder_match in self.placeholder_pattern.finditer(full_text):
                placeholder_full = placeholder_match.group(0)
                placeholder_name = placeholder_match.group(1).strip()

                if placeholder_name in data:
                    replacement_value = str(data[placeholder_name])
                    new_text = new_text.replace(placeholder_full, replacement_value, 1)
                    replaced_count += 1

            # 如果文本有变化，更新段落
            if new_text != full_text:
                # 保留第一个run的格式，清空其他runs
                if paragraph.runs:
                    first_run = paragraph.runs[0]
                    # 保存格式属性
                    font_name = first_run.font.name
                    font_size = first_run.font.size
                    font_bold = first_run.font.bold
                    font_italic = first_run.font.italic
                    font_underline = first_run.font.underline

                    # 清空所有runs
                    for run in paragraph.runs:
                        run.text = ""

                    # 设置新文本到第一个run
                    first_run.text = new_text

                    # 恢复格式
                    if font_name:
                        first_run.font.name = font_name
                    if font_size:
                        first_run.font.size = font_size
                    if font_bold is not None:
                        first_run.font.bold = font_bold
                    if font_italic is not None:
                        first_run.font.italic = font_italic
                    if font_underline is not None:
                        first_run.font.underline = font_underline

        return replaced_count

    def _fill_table(self, table, data: Dict[str, Any]) -> int:
        """
        填充表格中的占位符（保留格式）

        Args:
            table: 表格对象
            data: 填充数据

        Returns:
            替换数量
        """
        replaced_count = 0

        for row in table.rows:
            for cell in row.cells:
                # 填充单元格的段落
                replaced_count += self._fill_paragraphs(cell.paragraphs, data)

        return replaced_count

    def generate_batch_documents(
        self, template_path: str, data_list: list[Dict[str, Any]], output_dir: str
    ) -> Dict[str, Any]:
        """
        批量生成文档

        Args:
            template_path: 模板文件路径
            data_list: 数据列表
            output_dir: 输出目录

        Returns:
            生成结果
        """
        results = []
        success_count = 0
        error_count = 0

        output_dir_path = Path(output_dir)
        output_dir_path.mkdir(parents=True, exist_ok=True)

        for idx, data in enumerate(data_list):
            # 生成输出文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"document_{idx + 1}_{timestamp}.docx"
            output_path = output_dir_path / output_filename

            # 生成文档
            result = self.generate_document(template_path, data, str(output_path))
            results.append(result)

            if result["success"]:
                success_count += 1
            else:
                error_count += 1

        return {
            "success": error_count == 0,
            "message": f"批量生成完成: 成功 {success_count} 个, 失败 {error_count} 个",
            "total": len(data_list),
            "success_count": success_count,
            "error_count": error_count,
            "results": results,
        }

    def preview_document(self, template_path: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        预览文档（不保存，仅返回替换结果）

        Args:
            template_path: 模板文件路径
            data: 填充数据

        Returns:
            预览结果
        """
        try:
            doc = Document(template_path)
            preview_data = []

            # 预览段落
            for para_idx, paragraph in enumerate(doc.paragraphs):
                matches = self.placeholder_pattern.findall(paragraph.text)
                if matches:
                    original_text = paragraph.text
                    preview_text = original_text

                    for placeholder_name in matches:
                        placeholder_full = (
                            f"{settings.PLACEHOLDER_START}{placeholder_name}{settings.PLACEHOLDER_END}"
                        )
                        if placeholder_name.strip() in data:
                            replacement = str(data[placeholder_name.strip()])
                            preview_text = preview_text.replace(placeholder_full, replacement)

                    if original_text != preview_text:
                        preview_data.append(
                            {
                                "type": "paragraph",
                                "index": para_idx,
                                "original": original_text,
                                "preview": preview_text,
                            }
                        )

            # 预览表格
            for table_idx, table in enumerate(doc.tables):
                for row_idx, row in enumerate(table.rows):
                    for col_idx, cell in enumerate(row.cells):
                        matches = self.placeholder_pattern.findall(cell.text)
                        if matches:
                            original_text = cell.text
                            preview_text = original_text

                            for placeholder_name in matches:
                                placeholder_full = f"{settings.PLACEHOLDER_START}{placeholder_name}{settings.PLACEHOLDER_END}"
                                if placeholder_name.strip() in data:
                                    replacement = str(data[placeholder_name.strip()])
                                    preview_text = preview_text.replace(placeholder_full, replacement)

                            if original_text != preview_text:
                                preview_data.append(
                                    {
                                        "type": "table",
                                        "table_index": table_idx,
                                        "row": row_idx,
                                        "col": col_idx,
                                        "original": original_text,
                                        "preview": preview_text,
                                    }
                                )

            return {
                "success": True,
                "preview_data": preview_data,
                "total_changes": len(preview_data),
            }

        except Exception as e:
            return {"success": False, "error": str(e)}
