"""
占位符管理服务 - 管理模板中的占位符
"""
from docx import Document
from typing import List, Dict, Any, Set
import re
from pathlib import Path
from backend.config import settings
from backend.models.template import PlaceholderInfo


class PlaceholderManager:
    """占位符管理器"""

    def __init__(self):
        self.placeholder_pattern = re.compile(
            rf"{re.escape(settings.PLACEHOLDER_START)}(.*?){re.escape(settings.PLACEHOLDER_END)}"
        )

    def extract_placeholders(self, file_path: str) -> List[PlaceholderInfo]:
        """
        从Word文档中提取所有占位符

        Args:
            file_path: 文档路径

        Returns:
            占位符信息列表
        """
        try:
            doc = Document(file_path)
            placeholders_set: Set[str] = set()

            # 从段落中提取
            for paragraph in doc.paragraphs:
                matches = self.placeholder_pattern.findall(paragraph.text)
                placeholders_set.update(matches)

            # 从表格中提取
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        matches = self.placeholder_pattern.findall(cell.text)
                        placeholders_set.update(matches)

            # 转换为PlaceholderInfo对象
            placeholders = []
            for placeholder in sorted(placeholders_set):
                placeholder_name = placeholder.strip()
                placeholders.append(
                    PlaceholderInfo(
                        name=placeholder_name,
                        display_name=self._generate_display_name(placeholder_name),
                        description=self._generate_description(placeholder_name),
                        data_type=self._infer_data_type(placeholder_name),
                        required=True,
                        example=self._generate_example(placeholder_name),
                    )
                )

            return placeholders

        except Exception as e:
            print(f"Error extracting placeholders: {e}")
            return []

    def validate_data(
        self, data: Dict[str, Any], placeholders: List[PlaceholderInfo]
    ) -> Dict[str, Any]:
        """
        验证填充数据是否符合占位符要求

        Args:
            data: 待填充的数据
            placeholders: 占位符列表

        Returns:
            验证结果
        """
        errors = []
        warnings = []
        valid_data = {}

        # 创建占位符字典
        placeholder_dict = {p.name: p for p in placeholders}

        # 检查必填字段
        for placeholder in placeholders:
            if placeholder.required and placeholder.name not in data:
                errors.append(f"缺少必填字段: {placeholder.display_name} ({placeholder.name})")
            elif placeholder.name in data:
                value = data[placeholder.name]

                # 类型验证
                validation_result = self._validate_type(value, placeholder.data_type)
                if not validation_result["valid"]:
                    errors.append(
                        f"字段 {placeholder.display_name} ({placeholder.name}) 类型错误: {validation_result['message']}"
                    )
                else:
                    valid_data[placeholder.name] = value

        # 检查额外字段
        for key in data.keys():
            if key not in placeholder_dict:
                warnings.append(f"数据中包含未定义的字段: {key}")

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "valid_data": valid_data,
        }

    def _generate_display_name(self, placeholder_name: str) -> str:
        """根据占位符名称生成显示名称"""
        name_mapping = {
            "name": "姓名",
            "gender": "性别",
            "identity_no": "证件号码",
            "number_of_visitors": "来访人数",
            "address": "户籍地址",
            "residential_address": "居住地址",
            "contact_number": "联系电话",
            "phone": "电话",
            "mobile": "手机",
            "content": "反映问题及诉求",
            "organization": "单位",
            "department": "部门",
            "position": "职务",
            "title": "职称",
            "date": "日期",
            "issue": "问题",
            "demand": "诉求",
            "remark": "备注",
        }

        return name_mapping.get(placeholder_name, placeholder_name.replace("_", " ").title())

    def _generate_description(self, placeholder_name: str) -> str:
        """生成占位符描述"""
        description_mapping = {
            "name": "来访人员姓名",
            "gender": "性别（男/女）",
            "identity_no": "身份证号码或其他证件号码",
            "number_of_visitors": "来访人数",
            "address": "户籍所在地地址",
            "residential_address": "当前居住地址",
            "contact_number": "联系电话",
            "content": "反映的问题内容及诉求",
            "date": "日期（格式：YYYY-MM-DD）",
        }

        return description_mapping.get(placeholder_name, f"{placeholder_name} 字段")

    def _infer_data_type(self, placeholder_name: str) -> str:
        """推断占位符的数据类型"""
        if "number" in placeholder_name.lower() or placeholder_name in [
            "number_of_visitors",
            "count",
            "amount",
        ]:
            return "number"
        elif "date" in placeholder_name.lower() or placeholder_name in ["created_at", "updated_at"]:
            return "date"
        elif placeholder_name in ["is_active", "enabled", "verified"]:
            return "boolean"
        else:
            return "string"

    def _generate_example(self, placeholder_name: str) -> str:
        """生成示例值"""
        example_mapping = {
            "name": "张三",
            "gender": "男",
            "identity_no": "110101199001011234",
            "number_of_visitors": "1",
            "address": "北京市东城区XX街道XX号",
            "residential_address": "北京市朝阳区YY小区YY号楼",
            "contact_number": "13800138000",
            "content": "反映小区物业管理问题...",
            "date": "2023-11-20",
            "phone": "010-12345678",
            "mobile": "13800138000",
        }

        return example_mapping.get(placeholder_name, "示例值")

    def _validate_type(self, value: Any, data_type: str) -> Dict[str, Any]:
        """验证数据类型"""
        if data_type == "string":
            if not isinstance(value, str):
                return {"valid": False, "message": "应为字符串类型"}
            return {"valid": True, "message": ""}

        elif data_type == "number":
            try:
                float(value)
                return {"valid": True, "message": ""}
            except (ValueError, TypeError):
                return {"valid": False, "message": "应为数字类型"}

        elif data_type == "date":
            # 简单的日期格式验证
            date_pattern = re.compile(r"^\d{4}-\d{2}-\d{2}$")
            if isinstance(value, str) and date_pattern.match(value):
                return {"valid": True, "message": ""}
            return {"valid": False, "message": "应为日期格式 (YYYY-MM-DD)"}

        elif data_type == "boolean":
            if isinstance(value, bool):
                return {"valid": True, "message": ""}
            return {"valid": False, "message": "应为布尔类型"}

        return {"valid": True, "message": ""}

    def get_placeholder_schema(self, placeholders: List[PlaceholderInfo]) -> Dict[str, Any]:
        """
        生成占位符的JSON Schema

        Args:
            placeholders: 占位符列表

        Returns:
            JSON Schema
        """
        properties = {}
        required = []

        for placeholder in placeholders:
            prop = {
                "type": self._map_type_to_json_schema(placeholder.data_type),
                "description": placeholder.description or placeholder.display_name,
            }

            if placeholder.example:
                prop["example"] = placeholder.example

            properties[placeholder.name] = prop

            if placeholder.required:
                required.append(placeholder.name)

        return {
            "type": "object",
            "properties": properties,
            "required": required,
        }

    def _map_type_to_json_schema(self, data_type: str) -> str:
        """将数据类型映射到JSON Schema类型"""
        mapping = {
            "string": "string",
            "number": "number",
            "date": "string",
            "boolean": "boolean",
        }
        return mapping.get(data_type, "string")
