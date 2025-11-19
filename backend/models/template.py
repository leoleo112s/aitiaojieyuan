"""
模板数据模型
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime


class PlaceholderInfo(BaseModel):
    """占位符信息"""

    name: str = Field(..., description="占位符名称")
    display_name: str = Field(..., description="显示名称")
    description: Optional[str] = Field(None, description="描述")
    data_type: str = Field(default="string", description="数据类型: string, number, date, boolean")
    required: bool = Field(default=True, description="是否必填")
    default_value: Optional[str] = Field(None, description="默认值")
    example: Optional[str] = Field(None, description="示例值")


class TemplateCreate(BaseModel):
    """创建模板请求"""

    name: str = Field(..., description="模板名称")
    description: Optional[str] = Field(None, description="模板描述")
    category: Optional[str] = Field(None, description="模板分类")


class Template(BaseModel):
    """模板模型"""

    id: str = Field(..., description="模板ID")
    name: str = Field(..., description="模板名称")
    description: Optional[str] = Field(None, description="模板描述")
    category: Optional[str] = Field(None, description="模板分类")
    file_path: str = Field(..., description="文件路径")
    file_name: str = Field(..., description="文件名")
    placeholders: List[PlaceholderInfo] = Field(default_factory=list, description="占位符列表")
    created_at: datetime = Field(default_factory=datetime.now, description="创建时间")
    updated_at: datetime = Field(default_factory=datetime.now, description="更新时间")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "template_001",
                "name": "信访件登记表",
                "description": "群众信访件基本情况登记表",
                "category": "信访",
                "file_path": "/templates/template_001.docx",
                "file_name": "信访件基本情况登记表.docx",
                "placeholders": [
                    {
                        "name": "name",
                        "display_name": "姓名",
                        "data_type": "string",
                        "required": True,
                    }
                ],
            }
        }


class TemplateResponse(BaseModel):
    """模板响应"""

    success: bool = Field(..., description="是否成功")
    message: str = Field(..., description="响应消息")
    data: Optional[Template] = Field(None, description="模板数据")


class TemplateListResponse(BaseModel):
    """模板列表响应"""

    success: bool = Field(..., description="是否成功")
    message: str = Field(..., description="响应消息")
    data: List[Template] = Field(default_factory=list, description="模板列表")
    total: int = Field(default=0, description="总数")
