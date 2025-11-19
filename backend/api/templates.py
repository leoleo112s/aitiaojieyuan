"""
模板管理API路由
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from fastapi.responses import JSONResponse
from typing import Optional, List
import shutil
import uuid
from pathlib import Path
from datetime import datetime

from backend.config import settings
from backend.services import TemplateAnalyzer, PlaceholderManager
from backend.models.template import (
    Template,
    TemplateResponse,
    TemplateListResponse,
    PlaceholderInfo,
)
from backend.models.document import PlaceholderSuggestion

router = APIRouter()

# 初始化服务
template_analyzer = TemplateAnalyzer()
placeholder_manager = PlaceholderManager()

# 简单的内存存储（生产环境应使用数据库）
templates_db: dict[str, Template] = {}


@router.post("/upload", response_model=TemplateResponse)
async def upload_template(
    file: UploadFile = File(...),
    name: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    category: Optional[str] = Form(None),
):
    """
    上传模板文件

    Args:
        file: Word文档文件
        name: 模板名称
        description: 模板描述
        category: 模板分类

    Returns:
        模板信息
    """
    # 验证文件类型
    if not file.filename.endswith(".docx"):
        raise HTTPException(status_code=400, detail="仅支持 .docx 格式的文件")

    # 验证文件大小
    file_size = 0
    content = await file.read()
    file_size = len(content)

    if file_size > settings.MAX_UPLOAD_SIZE * 1024 * 1024:
        raise HTTPException(
            status_code=400, detail=f"文件大小超过限制 ({settings.MAX_UPLOAD_SIZE}MB)"
        )

    try:
        # 生成唯一ID和文件名
        template_id = f"template_{uuid.uuid4().hex[:8]}"
        file_extension = Path(file.filename).suffix
        new_filename = f"{template_id}{file_extension}"
        file_path = settings.TEMPLATES_DIR / new_filename

        # 保存文件
        with open(file_path, "wb") as f:
            f.write(content)

        # 提取占位符
        placeholders = placeholder_manager.extract_placeholders(str(file_path))

        # 创建模板对象
        template = Template(
            id=template_id,
            name=name or Path(file.filename).stem,
            description=description,
            category=category,
            file_path=str(file_path),
            file_name=file.filename,
            placeholders=placeholders,
            created_at=datetime.now(),
            updated_at=datetime.now(),
        )

        # 保存到数据库
        templates_db[template_id] = template

        return TemplateResponse(
            success=True, message="模板上传成功", data=template
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"上传失败: {str(e)}")


@router.get("/list", response_model=TemplateListResponse)
async def list_templates(
    category: Optional[str] = None, skip: int = 0, limit: int = 100
):
    """
    获取模板列表

    Args:
        category: 筛选分类
        skip: 跳过数量
        limit: 返回数量限制

    Returns:
        模板列表
    """
    templates = list(templates_db.values())

    # 分类筛选
    if category:
        templates = [t for t in templates if t.category == category]

    # 分页
    total = len(templates)
    templates = templates[skip : skip + limit]

    return TemplateListResponse(
        success=True, message="获取成功", data=templates, total=total
    )


@router.get("/{template_id}", response_model=TemplateResponse)
async def get_template(template_id: str):
    """
    获取单个模板详情

    Args:
        template_id: 模板ID

    Returns:
        模板信息
    """
    if template_id not in templates_db:
        raise HTTPException(status_code=404, detail="模板不存在")

    return TemplateResponse(
        success=True, message="获取成功", data=templates_db[template_id]
    )


@router.post("/{template_id}/analyze")
async def analyze_template(template_id: str):
    """
    分析模板，识别潜在的占位符位置

    Args:
        template_id: 模板ID

    Returns:
        分析结果
    """
    if template_id not in templates_db:
        raise HTTPException(status_code=404, detail="模板不存在")

    template = templates_db[template_id]
    result = template_analyzer.analyze_document(template.file_path)

    if not result["success"]:
        raise HTTPException(status_code=500, detail=result.get("error", "分析失败"))

    return {
        "success": True,
        "message": "分析完成",
        "data": {
            "template_id": template_id,
            "total_suggestions": result["total_suggestions"],
            "high_confidence": result["high_confidence"],
            "medium_confidence": result["medium_confidence"],
            "suggestions": [s.model_dump() for s in result["suggestions"]],
        },
    }


@router.post("/{template_id}/apply-placeholders")
async def apply_placeholders(template_id: str, replacements: List[dict]):
    """
    应用占位符到模板

    Args:
        template_id: 模板ID
        replacements: 替换列表

    Returns:
        处理结果
    """
    if template_id not in templates_db:
        raise HTTPException(status_code=404, detail="模板不存在")

    template = templates_db[template_id]

    # 创建新的模板文件
    new_template_id = f"template_{uuid.uuid4().hex[:8]}"
    new_filename = f"{new_template_id}.docx"
    new_file_path = settings.TEMPLATES_DIR / new_filename

    # 应用占位符
    success = template_analyzer.convert_to_template(
        template.file_path, replacements, str(new_file_path)
    )

    if not success:
        raise HTTPException(status_code=500, detail="应用占位符失败")

    # 提取新的占位符列表
    placeholders = placeholder_manager.extract_placeholders(str(new_file_path))

    # 创建新模板
    new_template = Template(
        id=new_template_id,
        name=f"{template.name} (已添加占位符)",
        description=template.description,
        category=template.category,
        file_path=str(new_file_path),
        file_name=new_filename,
        placeholders=placeholders,
        created_at=datetime.now(),
        updated_at=datetime.now(),
    )

    templates_db[new_template_id] = new_template

    return TemplateResponse(
        success=True,
        message=f"成功应用 {len(replacements)} 个占位符",
        data=new_template,
    )


@router.delete("/{template_id}")
async def delete_template(template_id: str):
    """
    删除模板

    Args:
        template_id: 模板ID

    Returns:
        删除结果
    """
    if template_id not in templates_db:
        raise HTTPException(status_code=404, detail="模板不存在")

    template = templates_db[template_id]

    # 删除文件
    try:
        Path(template.file_path).unlink(missing_ok=True)
    except Exception as e:
        print(f"删除文件失败: {e}")

    # 从数据库删除
    del templates_db[template_id]

    return {"success": True, "message": "模板删除成功"}


@router.get("/{template_id}/schema")
async def get_template_schema(template_id: str):
    """
    获取模板的数据Schema

    Args:
        template_id: 模板ID

    Returns:
        JSON Schema
    """
    if template_id not in templates_db:
        raise HTTPException(status_code=404, detail="模板不存在")

    template = templates_db[template_id]
    schema = placeholder_manager.get_placeholder_schema(template.placeholders)

    return {"success": True, "message": "获取成功", "data": schema}
