"""
文档生成API路由
"""
from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import FileResponse
from typing import Optional, List, Dict, Any
import json
from pathlib import Path
from datetime import datetime
import uuid

from backend.config import settings
from backend.services import DocumentGenerator, PlaceholderManager
from backend.models.document import DocumentGenerate, DocumentResponse
from backend.api.templates import templates_db

router = APIRouter()

# 初始化服务
document_generator = DocumentGenerator()
placeholder_manager = PlaceholderManager()


@router.post("/generate", response_model=DocumentResponse)
async def generate_document(request: DocumentGenerate):
    """
    生成文档

    Args:
        request: 文档生成请求

    Returns:
        生成结果
    """
    # 验证模板是否存在
    if request.template_id not in templates_db:
        raise HTTPException(status_code=404, detail="模板不存在")

    template = templates_db[request.template_id]

    # 验证数据
    validation_result = placeholder_manager.validate_data(
        request.data, template.placeholders
    )

    if not validation_result["valid"]:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "数据验证失败",
                "errors": validation_result["errors"],
                "warnings": validation_result["warnings"],
            },
        )

    # 生成输出文件名
    if request.output_name:
        output_filename = request.output_name
        if not output_filename.endswith(".docx"):
            output_filename += ".docx"
    else:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = f"{template.name}_{timestamp}.docx"

    output_path = settings.OUTPUT_DIR / output_filename

    # 生成文档
    result = document_generator.generate_document(
        template.file_path, validation_result["valid_data"], str(output_path)
    )

    if not result["success"]:
        raise HTTPException(status_code=500, detail=result.get("message", "生成失败"))

    # 构建文件URL
    file_url = f"/outputs/{output_filename}"

    return DocumentResponse(
        success=True,
        message=result["message"],
        file_path=str(output_path),
        file_url=file_url,
        generated_at=datetime.now(),
    )


@router.post("/generate-batch")
async def generate_batch_documents(template_id: str, data_list: List[Dict[str, Any]]):
    """
    批量生成文档

    Args:
        template_id: 模板ID
        data_list: 数据列表

    Returns:
        批量生成结果
    """
    # 验证模板是否存在
    if template_id not in templates_db:
        raise HTTPException(status_code=404, detail="模板不存在")

    template = templates_db[template_id]

    # 批量生成
    result = document_generator.generate_batch_documents(
        template.file_path, data_list, str(settings.OUTPUT_DIR)
    )

    return {
        "success": result["success"],
        "message": result["message"],
        "total": result["total"],
        "success_count": result["success_count"],
        "error_count": result["error_count"],
        "results": result["results"],
    }


@router.post("/preview")
async def preview_document(request: DocumentGenerate):
    """
    预览文档（不生成实际文件）

    Args:
        request: 文档生成请求

    Returns:
        预览结果
    """
    # 验证模板是否存在
    if request.template_id not in templates_db:
        raise HTTPException(status_code=404, detail="模板不存在")

    template = templates_db[request.template_id]

    # 验证数据
    validation_result = placeholder_manager.validate_data(
        request.data, template.placeholders
    )

    # 预览
    preview_result = document_generator.preview_document(
        template.file_path, request.data
    )

    if not preview_result["success"]:
        raise HTTPException(
            status_code=500, detail=preview_result.get("error", "预览失败")
        )

    return {
        "success": True,
        "message": "预览成功",
        "validation": validation_result,
        "preview": preview_result["preview_data"],
        "total_changes": preview_result["total_changes"],
    }


@router.post("/import-json")
async def import_json_data(file: UploadFile = File(...)):
    """
    导入JSON数据文件

    Args:
        file: JSON文件

    Returns:
        解析后的数据
    """
    if not file.filename.endswith(".json"):
        raise HTTPException(status_code=400, detail="仅支持 .json 格式的文件")

    try:
        content = await file.read()
        data = json.loads(content)

        # 验证数据格式
        if isinstance(data, dict):
            # 单条数据
            return {
                "success": True,
                "message": "JSON数据导入成功",
                "data_type": "single",
                "data": data,
            }
        elif isinstance(data, list):
            # 多条数据
            return {
                "success": True,
                "message": f"JSON数据导入成功，共 {len(data)} 条",
                "data_type": "batch",
                "data": data,
                "count": len(data),
            }
        else:
            raise HTTPException(
                status_code=400, detail="JSON数据格式不正确，应为对象或数组"
            )

    except json.JSONDecodeError as e:
        raise HTTPException(status_code=400, detail=f"JSON解析失败: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"导入失败: {str(e)}")


@router.get("/download/{filename}")
async def download_document(filename: str):
    """
    下载生成的文档

    Args:
        filename: 文件名

    Returns:
        文件响应
    """
    file_path = settings.OUTPUT_DIR / filename

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="文件不存在")

    return FileResponse(
        path=str(file_path),
        filename=filename,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )


@router.post("/validate-data")
async def validate_data(template_id: str, data: Dict[str, Any]):
    """
    验证数据是否符合模板要求

    Args:
        template_id: 模板ID
        data: 待验证的数据

    Returns:
        验证结果
    """
    # 验证模板是否存在
    if template_id not in templates_db:
        raise HTTPException(status_code=404, detail="模板不存在")

    template = templates_db[template_id]

    # 验证数据
    validation_result = placeholder_manager.validate_data(data, template.placeholders)

    return {
        "success": True,
        "message": "验证完成",
        "validation": validation_result,
    }
