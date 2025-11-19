<template>
  <div class="document-generate">
    <a-row :gutter="16">
      <!-- 左侧：选择模板和填写数据 -->
      <a-col :span="16">
        <a-card title="生成文档" :bordered="false">
          <a-steps :current="currentStep" style="margin-bottom: 24px">
            <a-step title="选择模板" />
            <a-step title="填写数据" />
            <a-step title="生成文档" />
          </a-steps>

          <!-- 步骤1: 选择模板 -->
          <div v-if="currentStep === 0">
            <a-select
              v-model:value="selectedTemplateId"
              placeholder="请选择模板"
              style="width: 100%"
              size="large"
              @change="handleTemplateChange"
            >
              <a-select-option
                v-for="template in templates"
                :key="template.id"
                :value="template.id"
              >
                {{ template.name }}
                <span style="color: #999; margin-left: 8px">
                  ({{ template.placeholders?.length || 0 }} 个字段)
                </span>
              </a-select-option>
            </a-select>

            <a-divider />

            <div v-if="selectedTemplate">
              <h3>模板信息</h3>
              <a-descriptions :column="2" bordered>
                <a-descriptions-item label="模板名称">
                  {{ selectedTemplate.name }}
                </a-descriptions-item>
                <a-descriptions-item label="分类">
                  {{ selectedTemplate.category || '未分类' }}
                </a-descriptions-item>
                <a-descriptions-item label="描述" :span="2">
                  {{ selectedTemplate.description || '无描述' }}
                </a-descriptions-item>
              </a-descriptions>
            </div>

            <div style="margin-top: 24px; text-align: right">
              <a-button
                type="primary"
                size="large"
                :disabled="!selectedTemplateId"
                @click="currentStep = 1"
              >
                下一步
              </a-button>
            </div>
          </div>

          <!-- 步骤2: 填写数据 -->
          <div v-if="currentStep === 1">
            <a-tabs v-model:activeKey="dataInputMode">
              <a-tab-pane key="manual" tab="手动填写">
                <a-form
                  :model="formData"
                  layout="vertical"
                  :label-col="{ span: 24 }"
                  :wrapper-col="{ span: 24 }"
                >
                  <a-form-item
                    v-for="placeholder in selectedTemplate?.placeholders || []"
                    :key="placeholder.name"
                    :label="placeholder.display_name"
                    :required="placeholder.required"
                  >
                    <template #extra>
                      <span v-if="placeholder.description">
                        {{ placeholder.description }}
                      </span>
                      <span v-if="placeholder.example" style="color: #999">
                        示例: {{ placeholder.example }}
                      </span>
                    </template>

                    <a-input
                      v-if="placeholder.data_type === 'string' && placeholder.name !== 'content'"
                      v-model:value="formData[placeholder.name]"
                      :placeholder="placeholder.example"
                    />

                    <a-textarea
                      v-else-if="placeholder.name === 'content'"
                      v-model:value="formData[placeholder.name]"
                      :rows="4"
                      :placeholder="placeholder.example"
                    />

                    <a-input-number
                      v-else-if="placeholder.data_type === 'number'"
                      v-model:value="formData[placeholder.name]"
                      style="width: 100%"
                    />

                    <a-date-picker
                      v-else-if="placeholder.data_type === 'date'"
                      v-model:value="formData[placeholder.name]"
                      style="width: 100%"
                      format="YYYY-MM-DD"
                    />

                    <a-switch
                      v-else-if="placeholder.data_type === 'boolean'"
                      v-model:checked="formData[placeholder.name]"
                    />
                  </a-form-item>
                </a-form>
              </a-tab-pane>

              <a-tab-pane key="json" tab="导入JSON">
                <a-space direction="vertical" style="width: 100%">
                  <a-upload
                    :before-upload="handleJsonUpload"
                    :show-upload-list="false"
                    accept=".json"
                  >
                    <a-button>
                      <UploadOutlined />
                      上传JSON文件
                    </a-button>
                  </a-upload>

                  <a-divider>或者直接粘贴JSON</a-divider>

                  <a-textarea
                    v-model:value="jsonInput"
                    :rows="10"
                    placeholder="粘贴JSON数据..."
                    @blur="parseJsonInput"
                  />

                  <a-button type="primary" @click="parseJsonInput">
                    解析JSON
                  </a-button>
                </a-space>
              </a-tab-pane>
            </a-tabs>

            <div style="margin-top: 24px; text-align: right">
              <a-space>
                <a-button @click="currentStep = 0">
                  上一步
                </a-button>
                <a-button type="default" @click="previewDocument">
                  预览
                </a-button>
                <a-button type="primary" @click="currentStep = 2">
                  下一步
                </a-button>
              </a-space>
            </div>
          </div>

          <!-- 步骤3: 生成文档 -->
          <div v-if="currentStep === 2">
            <a-result
              v-if="!generated"
              title="准备生成文档"
              sub-title="请确认数据无误后点击生成按钮"
            >
              <template #extra>
                <a-space>
                  <a-button @click="currentStep = 1">
                    返回修改
                  </a-button>
                  <a-button
                    type="primary"
                    size="large"
                    :loading="generating"
                    @click="generateDocument"
                  >
                    生成文档
                  </a-button>
                </a-space>
              </template>
            </a-result>

            <a-result
              v-else
              status="success"
              title="文档生成成功!"
              :sub-title="generatedFileName"
            >
              <template #extra>
                <a-space>
                  <a-button type="primary" @click="downloadDocument">
                    下载文档
                  </a-button>
                  <a-button @click="resetForm">
                    继续生成
                  </a-button>
                </a-space>
              </template>
            </a-result>
          </div>
        </a-card>
      </a-col>

      <!-- 右侧：数据预览 -->
      <a-col :span="8">
        <a-card title="数据预览" :bordered="false">
          <a-descriptions
            v-if="selectedTemplate"
            :column="1"
            size="small"
            bordered
          >
            <a-descriptions-item
              v-for="placeholder in selectedTemplate.placeholders"
              :key="placeholder.name"
              :label="placeholder.display_name"
            >
              <span v-if="formData[placeholder.name]">
                {{ formData[placeholder.name] }}
              </span>
              <span v-else style="color: #ccc">
                未填写
              </span>
            </a-descriptions-item>
          </a-descriptions>

          <a-empty v-else description="请先选择模板" />
        </a-card>

        <!-- 数据验证结果 -->
        <a-card
          v-if="validationResult"
          title="数据验证"
          :bordered="false"
          style="margin-top: 16px"
        >
          <a-alert
            v-if="validationResult.valid"
            message="数据验证通过"
            type="success"
            show-icon
          />
          <a-alert
            v-else
            message="数据验证失败"
            type="error"
            show-icon
          >
            <template #description>
              <ul>
                <li v-for="(error, index) in validationResult.errors" :key="index">
                  {{ error }}
                </li>
              </ul>
            </template>
          </a-alert>

          <div v-if="validationResult.warnings?.length" style="margin-top: 12px">
            <a-alert
              message="警告"
              type="warning"
              show-icon
            >
              <template #description>
                <ul>
                  <li v-for="(warning, index) in validationResult.warnings" :key="index">
                    {{ warning }}
                  </li>
                </ul>
              </template>
            </a-alert>
          </div>
        </a-card>
      </a-col>
    </a-row>

    <!-- 预览弹窗 -->
    <a-modal
      v-model:open="previewModalVisible"
      title="文档预览"
      :footer="null"
      width="900px"
    >
      <a-alert
        v-if="previewData"
        :message="`将进行 ${previewData.total_changes} 处替换`"
        type="info"
        show-icon
        style="margin-bottom: 16px"
      />

      <a-table
        v-if="previewData"
        :columns="previewColumns"
        :data-source="previewData.preview"
        :pagination="{ pageSize: 5 }"
        size="small"
      >
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'original'">
            <a-typography-text delete>{{ record.original }}</a-typography-text>
          </template>
          <template v-else-if="column.key === 'preview'">
            <a-typography-text type="success">{{ record.preview }}</a-typography-text>
          </template>
        </template>
      </a-table>
    </a-modal>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { message } from 'ant-design-vue'
import { UploadOutlined } from '@ant-design/icons-vue'
import { templateAPI, documentAPI } from '@/api'

const currentStep = ref(0)
const templates = ref([])
const selectedTemplateId = ref(null)
const selectedTemplate = ref(null)

const dataInputMode = ref('manual')
const formData = ref({})
const jsonInput = ref('')

const validationResult = ref(null)
const generating = ref(false)
const generated = ref(false)
const generatedFileName = ref('')
const generatedFileUrl = ref('')

const previewModalVisible = ref(false)
const previewData = ref(null)

const previewColumns = [
  { title: '位置', dataIndex: 'type', key: 'type', width: 80 },
  { title: '原始内容', key: 'original', ellipsis: true },
  { title: '替换后', key: 'preview', ellipsis: true }
]

const loadTemplates = async () => {
  try {
    const response = await templateAPI.getTemplates()
    templates.value = response.data || []
  } catch (error) {
    message.error('加载模板列表失败')
  }
}

const handleTemplateChange = async (templateId) => {
  try {
    const response = await templateAPI.getTemplate(templateId)
    selectedTemplate.value = response.data
    // 初始化表单数据
    formData.value = {}
    selectedTemplate.value.placeholders.forEach(p => {
      if (p.default_value) {
        formData.value[p.name] = p.default_value
      }
    })
  } catch (error) {
    message.error('加载模板详情失败')
  }
}

const handleJsonUpload = async (file) => {
  try {
    const response = await documentAPI.importJsonData(file)
    if (response.data.data_type === 'single') {
      formData.value = response.data.data
      message.success('JSON数据导入成功')
    } else {
      message.warning('检测到批量数据，请使用批量生成功能')
    }
  } catch (error) {
    message.error('JSON导入失败')
  }
  return false
}

const parseJsonInput = () => {
  try {
    const data = JSON.parse(jsonInput.value)
    formData.value = data
    message.success('JSON解析成功')
  } catch (error) {
    message.error('JSON格式错误')
  }
}

const validateData = async () => {
  try {
    const response = await documentAPI.validateData(selectedTemplateId.value, formData.value)
    validationResult.value = response.validation
    return response.validation.valid
  } catch (error) {
    message.error('数据验证失败')
    return false
  }
}

const previewDocument = async () => {
  const isValid = await validateData()
  if (!isValid) {
    message.warning('请先修正数据错误')
    return
  }

  try {
    const response = await documentAPI.previewDocument({
      template_id: selectedTemplateId.value,
      data: formData.value
    })
    previewData.value = response
    previewModalVisible.value = true
  } catch (error) {
    message.error('预览失败')
  }
}

const generateDocument = async () => {
  const isValid = await validateData()
  if (!isValid) {
    message.warning('请先修正数据错误')
    return
  }

  generating.value = true
  try {
    const response = await documentAPI.generateDocument({
      template_id: selectedTemplateId.value,
      data: formData.value
    })

    if (response.success) {
      generated.value = true
      generatedFileName.value = response.file_path?.split('/').pop() || '文档'
      generatedFileUrl.value = response.file_url
      message.success(response.message)
    }
  } catch (error) {
    message.error('文档生成失败')
  } finally {
    generating.value = false
  }
}

const downloadDocument = () => {
  if (generatedFileUrl.value) {
    window.open(generatedFileUrl.value, '_blank')
  }
}

const resetForm = () => {
  currentStep.value = 0
  selectedTemplateId.value = null
  selectedTemplate.value = null
  formData.value = {}
  jsonInput.value = ''
  validationResult.value = null
  generated.value = false
  generatedFileName.value = ''
  generatedFileUrl.value = ''
}

watch(() => formData.value, () => {
  if (selectedTemplateId.value) {
    validateData()
  }
}, { deep: true })

onMounted(() => {
  loadTemplates()
})
</script>

<style scoped>
.document-generate {
  max-width: 1400px;
  margin: 0 auto;
}
</style>
