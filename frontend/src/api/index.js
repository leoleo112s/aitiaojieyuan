import axios from 'axios'
import { message } from 'ant-design-vue'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器
api.interceptors.request.use(
  config => {
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 响应拦截器
api.interceptors.response.use(
  response => {
    return response.data
  },
  error => {
    const errorMessage = error.response?.data?.detail || error.message || '请求失败'
    message.error(errorMessage)
    return Promise.reject(error)
  }
)

// 模板相关API
export const templateAPI = {
  // 上传模板
  uploadTemplate(formData) {
    return axios.post('/api/templates/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },

  // 获取模板列表
  getTemplates(params = {}) {
    return api.get('/templates/list', { params })
  },

  // 获取模板详情
  getTemplate(templateId) {
    return api.get(`/templates/${templateId}`)
  },

  // 分析模板
  analyzeTemplate(templateId) {
    return api.post(`/templates/${templateId}/analyze`)
  },

  // 应用占位符
  applyPlaceholders(templateId, replacements) {
    return api.post(`/templates/${templateId}/apply-placeholders`, replacements)
  },

  // 删除模板
  deleteTemplate(templateId) {
    return api.delete(`/templates/${templateId}`)
  },

  // 获取模板Schema
  getTemplateSchema(templateId) {
    return api.get(`/templates/${templateId}/schema`)
  }
}

// 文档相关API
export const documentAPI = {
  // 生成文档
  generateDocument(data) {
    return api.post('/documents/generate', data)
  },

  // 批量生成文档
  generateBatchDocuments(templateId, dataList) {
    return api.post('/documents/generate-batch', dataList, {
      params: { template_id: templateId }
    })
  },

  // 预览文档
  previewDocument(data) {
    return api.post('/documents/preview', data)
  },

  // 导入JSON数据
  importJsonData(file) {
    const formData = new FormData()
    formData.append('file', file)
    return axios.post('/api/documents/import-json', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },

  // 验证数据
  validateData(templateId, data) {
    return api.post('/documents/validate-data', data, {
      params: { template_id: templateId }
    })
  },

  // 下载文档
  downloadDocument(filename) {
    return `/api/documents/download/${filename}`
  }
}

export default api
