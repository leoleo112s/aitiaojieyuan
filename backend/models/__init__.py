"""
数据模型
"""
from .template import Template, TemplateCreate, TemplateResponse
from .document import DocumentGenerate, DocumentResponse, PlaceholderSuggestion

__all__ = [
    "Template",
    "TemplateCreate",
    "TemplateResponse",
    "DocumentGenerate",
    "DocumentResponse",
    "PlaceholderSuggestion",
]
