"""
文档数据模型
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class PlaceholderSuggestion(BaseModel):
    """占位符建议"""

    text: str = Field(..., description="原始文本")
    suggested_placeholder: str = Field(..., description="建议的占位符名称")
    context: str = Field(..., description="上下文")
    confidence: float = Field(..., description="置信度 0-1")
    location: Dict[str, Any] = Field(..., description="位置信息")


class AnalysisResult(BaseModel):
    """模板分析结果"""

    template_id: str = Field(..., description="模板ID")
    suggestions: List[PlaceholderSuggestion] = Field(default_factory=list, description="占位符建议列表")
    auto_detected: int = Field(default=0, description="自动检测到的占位符数量")
    manual_review_needed: int = Field(default=0, description="需要人工审核的数量")


class DocumentGenerate(BaseModel):
    """文档生成请求"""

    template_id: str = Field(..., description="模板ID")
    data: Dict[str, Any] = Field(..., description="填充数据")
    output_format: str = Field(default="docx", description="输出格式")
    output_name: Optional[str] = Field(None, description="输出文件名")

    class Config:
        json_schema_extra = {
            "example": {
                "template_id": "template_001",
                "data": {
                    "name": "张三",
                    "gender": "男",
                    "identity_no": "110101199001011234",
                    "number_of_visitors": "1",
                    "address": "北京市东城区XX街道",
                    "residential_address": "北京市朝阳区YY小区",
                    "contact_number": "13800138000",
                    "content": "反映小区物业管理问题",
                },
                "output_format": "docx",
                "output_name": "信访件_张三_20231120.docx",
            }
        }


class DocumentResponse(BaseModel):
    """文档生成响应"""

    success: bool = Field(..., description="是否成功")
    message: str = Field(..., description="响应消息")
    file_path: Optional[str] = Field(None, description="生成的文件路径")
    file_url: Optional[str] = Field(None, description="文件下载URL")
    generated_at: datetime = Field(default_factory=datetime.now, description="生成时间")
