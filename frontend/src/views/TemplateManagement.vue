<template>
  <div class="template-management">
    <a-card title="模板管理" :bordered="false">
      <template #extra>
        <a-button type="primary" @click="showUploadModal">
          <template #icon><UploadOutlined /></template>
          上传模板
        </a-button>
      </template>

      <a-table
        :columns="columns"
        :data-source="templates"
        :loading="loading"
        :pagination="pagination"
        @change="handleTableChange"
        row-key="id"
      >
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'placeholders'">
            <a-tag color="blue">{{ record.placeholders?.length || 0 }} 个占位符</a-tag>
          </template>
          <template v-else-if="column.key === 'created_at'">
            {{ formatDate(record.created_at) }}
          </template>
          <template v-else-if="column.key === 'action'">
            <a-space>
              <a-button type="link" size="small" @click="viewTemplate(record)">
                查看
              </a-button>
              <a-button type="link" size="small" @click="analyzeTemplate(record)">
                分析占位符
              </a-button>
              <a-popconfirm
                title="确定要删除这个模板吗?"
                ok-text="确定"
                cancel-text="取消"
                @confirm="deleteTemplate(record)"
              >
                <a-button type="link" size="small" danger>
                  删除
                </a-button>
              </a-popconfirm>
            </a-space>
          </template>
        </template>
      </a-table>
    </a-card>

    <!-- 上传模板弹窗 -->
    <a-modal
      v-model:open="uploadModalVisible"
      title="上传模板"
      @ok="handleUpload"
      @cancel="resetUploadForm"
      :confirmLoading="uploading"
    >
      <a-form :model="uploadForm" layout="vertical">
        <a-form-item label="模板文件" required>
          <a-upload
            v-model:file-list="fileList"
            :before-upload="beforeUpload"
            :max-count="1"
            accept=".docx"
          >
            <a-button>
              <UploadOutlined />
              选择文件 (.docx)
            </a-button>
          </a-upload>
        </a-form-item>
        <a-form-item label="模板名称">
          <a-input v-model:value="uploadForm.name" placeholder="留空则使用文件名" />
        </a-form-item>
        <a-form-item label="模板描述">
          <a-textarea v-model:value="uploadForm.description" :rows="3" />
        </a-form-item>
        <a-form-item label="模板分类">
          <a-input v-model:value="uploadForm.category" placeholder="例如：信访、办公等" />
        </a-form-item>
      </a-form>
    </a-modal>

    <!-- 模板详情弹窗 -->
    <a-modal
      v-model:open="detailModalVisible"
      title="模板详情"
      :footer="null"
      width="800px"
    >
      <a-descriptions v-if="currentTemplate" :column="2" bordered>
        <a-descriptions-item label="模板名称" :span="2">
          {{ currentTemplate.name }}
        </a-descriptions-item>
        <a-descriptions-item label="文件名" :span="2">
          {{ currentTemplate.file_name }}
        </a-descriptions-item>
        <a-descriptions-item label="分类">
          {{ currentTemplate.category || '未分类' }}
        </a-descriptions-item>
        <a-descriptions-item label="创建时间">
          {{ formatDate(currentTemplate.created_at) }}
        </a-descriptions-item>
        <a-descriptions-item label="描述" :span="2">
          {{ currentTemplate.description || '无描述' }}
        </a-descriptions-item>
      </a-descriptions>

      <a-divider>占位符列表</a-divider>
      <a-table
        :columns="placeholderColumns"
        :data-source="currentTemplate?.placeholders || []"
        :pagination="false"
        size="small"
        row-key="name"
      >
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'required'">
            <a-tag :color="record.required ? 'red' : 'default'">
              {{ record.required ? '必填' : '可选' }}
            </a-tag>
          </template>
        </template>
      </a-table>
    </a-modal>

    <!-- 分析结果弹窗 -->
    <a-modal
      v-model:open="analysisModalVisible"
      title="占位符分析结果"
      :footer="null"
      width="1000px"
    >
      <a-alert
        v-if="analysisResult"
        :message="`共发现 ${analysisResult.total_suggestions} 个潜在占位符位置`"
        :description="`高置信度: ${analysisResult.high_confidence} 个，中等置信度: ${analysisResult.medium_confidence} 个`"
        type="info"
        show-icon
        style="margin-bottom: 16px"
      />

      <a-table
        v-if="analysisResult"
        :columns="suggestionColumns"
        :data-source="analysisResult.suggestions || []"
        :pagination="{ pageSize: 10 }"
        size="small"
        row-key="text"
      >
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'confidence'">
            <a-progress
              :percent="Math.round(record.confidence * 100)"
              :status="record.confidence >= 0.8 ? 'success' : 'normal'"
              size="small"
            />
          </template>
          <template v-else-if="column.key === 'location'">
            <a-tag>{{ record.location.type }}</a-tag>
            <span v-if="record.location.pattern">{{ record.location.pattern }}</span>
          </template>
        </template>
      </a-table>
    </a-modal>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { message } from 'ant-design-vue'
import { UploadOutlined } from '@ant-design/icons-vue'
import { templateAPI } from '@/api'

const loading = ref(false)
const templates = ref([])
const pagination = ref({
  current: 1,
  pageSize: 10,
  total: 0
})

const columns = [
  { title: '模板名称', dataIndex: 'name', key: 'name' },
  { title: '分类', dataIndex: 'category', key: 'category' },
  { title: '占位符', key: 'placeholders' },
  { title: '创建时间', key: 'created_at', width: 180 },
  { title: '操作', key: 'action', width: 250 }
]

const placeholderColumns = [
  { title: '字段名', dataIndex: 'name', key: 'name' },
  { title: '显示名称', dataIndex: 'display_name', key: 'display_name' },
  { title: '数据类型', dataIndex: 'data_type', key: 'data_type' },
  { title: '是否必填', key: 'required' },
  { title: '示例', dataIndex: 'example', key: 'example' }
]

const suggestionColumns = [
  { title: '原始文本', dataIndex: 'text', key: 'text', width: 200 },
  { title: '建议占位符', dataIndex: 'suggested_placeholder', key: 'suggested_placeholder' },
  { title: '上下文', dataIndex: 'context', key: 'context', ellipsis: true },
  { title: '置信度', key: 'confidence', width: 150 },
  { title: '位置', key: 'location', width: 150 }
]

// 上传相关
const uploadModalVisible = ref(false)
const uploading = ref(false)
const fileList = ref([])
const uploadForm = ref({
  name: '',
  description: '',
  category: ''
})

// 详情相关
const detailModalVisible = ref(false)
const currentTemplate = ref(null)

// 分析相关
const analysisModalVisible = ref(false)
const analysisResult = ref(null)

const loadTemplates = async () => {
  loading.value = true
  try {
    const response = await templateAPI.getTemplates({
      skip: (pagination.value.current - 1) * pagination.value.pageSize,
      limit: pagination.value.pageSize
    })
    templates.value = response.data || []
    pagination.value.total = response.total || 0
  } catch (error) {
    message.error('加载模板列表失败')
  } finally {
    loading.value = false
  }
}

const handleTableChange = (newPagination) => {
  pagination.value = newPagination
  loadTemplates()
}

const showUploadModal = () => {
  uploadModalVisible.value = true
}

const beforeUpload = (file) => {
  const isDocx = file.name.endsWith('.docx')
  if (!isDocx) {
    message.error('只能上传 .docx 格式的文件!')
  }
  return false
}

const handleUpload = async () => {
  if (fileList.value.length === 0) {
    message.warning('请选择要上传的文件')
    return
  }

  uploading.value = true
  const formData = new FormData()
  formData.append('file', fileList.value[0].originFileObj)

  if (uploadForm.value.name) {
    formData.append('name', uploadForm.value.name)
  }
  if (uploadForm.value.description) {
    formData.append('description', uploadForm.value.description)
  }
  if (uploadForm.value.category) {
    formData.append('category', uploadForm.value.category)
  }

  try {
    const response = await templateAPI.uploadTemplate(formData)
    message.success('模板上传成功')
    uploadModalVisible.value = false
    resetUploadForm()
    loadTemplates()
  } catch (error) {
    console.error('Upload error:', error)
  } finally {
    uploading.value = false
  }
}

const resetUploadForm = () => {
  fileList.value = []
  uploadForm.value = {
    name: '',
    description: '',
    category: ''
  }
}

const viewTemplate = async (template) => {
  try {
    const response = await templateAPI.getTemplate(template.id)
    currentTemplate.value = response.data
    detailModalVisible.value = true
  } catch (error) {
    message.error('加载模板详情失败')
  }
}

const analyzeTemplate = async (template) => {
  loading.value = true
  try {
    const response = await templateAPI.analyzeTemplate(template.id)
    analysisResult.value = response.data
    analysisModalVisible.value = true
  } catch (error) {
    message.error('分析模板失败')
  } finally {
    loading.value = false
  }
}

const deleteTemplate = async (template) => {
  try {
    await templateAPI.deleteTemplate(template.id)
    message.success('模板删除成功')
    loadTemplates()
  } catch (error) {
    message.error('删除模板失败')
  }
}

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN')
}

onMounted(() => {
  loadTemplates()
})
</script>

<style scoped>
.template-management {
  max-width: 1400px;
  margin: 0 auto;
}
</style>
