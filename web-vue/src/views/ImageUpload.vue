<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <span>图片动作分析</span>
      </template>
      
      <el-form :model="form" label-width="120px">
        <el-form-item label="动作类型">
          <el-select v-model="form.action_type" placeholder="请选择动作类型" style="width: 300px;">
            <el-option
              v-for="(name, key) in ACTION_TYPES"
              :key="key"
              :label="name"
              :value="key"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="使用AI分析">
          <el-switch v-model="form.use_llm" />
          <span style="margin-left: 10px; color: #999; font-size: 12px;">
            （开启后将使用AI大模型进行动作规范性分析）
          </span>
        </el-form-item>
        
        <el-form-item label="上传图片">
          <el-upload
            ref="uploadRef"
            :auto-upload="false"
            :limit="1"
            :on-change="handleFileChange"
            :on-exceed="handleExceed"
            accept="image/*"
            drag
          >
            <el-icon class="el-icon--upload"><upload-filled /></el-icon>
            <div class="el-upload__text">
              将文件拖到此处，或<em>点击上传</em>
            </div>
            <template #tip>
              <div class="el-upload__tip">
                支持jpg/png格式图片
              </div>
            </template>
          </el-upload>
        </el-form-item>
        
        <el-form-item v-if="previewUrl">
          <img :src="previewUrl" style="max-width: 400px; border-radius: 8px;" />
        </el-form-item>
        
        <el-form-item>
          <el-button
            type="primary"
            :loading="uploading"
            :disabled="!form.action_type || !fileList.length"
            @click="handleUpload"
          >
            开始分析
          </el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
      
      <el-divider v-if="result" />
      
      <div v-if="result" class="result-section">
        <h3>分析结果</h3>
        <el-row :gutter="20">
          <el-col :span="12">
            <div class="result-item">
              <div class="label">关键角度</div>
              <div class="value">{{ result.angle }}°</div>
            </div>
            <div class="result-item">
              <div class="label">动作状态</div>
              <div class="value">{{ result.pose_state }}</div>
            </div>
          </el-col>
          <el-col :span="12">
            <img v-if="result.result_image" :src="result.result_image" style="max-width: 100%; border-radius: 8px;" />
          </el-col>
        </el-row>
        
        <div v-if="result.llm_analysis" class="ai-analysis">
          <h4>AI分析结果</h4>
          <el-alert
            :title="result.is_standard ? '动作标准' : '动作需要改进'"
            :type="result.is_standard ? 'success' : 'warning'"
            :closable="false"
          />
          <p>{{ result.llm_analysis }}</p>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { ElMessage, type UploadInstance, type UploadFile, type UploadFiles } from 'element-plus'
import { analyzeImage } from '@/api/image'
import { ACTION_TYPES } from '@/types'

const uploadRef = ref<UploadInstance>()
const uploading = ref(false)
const fileList = ref<UploadFile[]>([])
const previewUrl = ref('')
const result = ref<any>(null)

const form = reactive({
  action_type: '',
  use_llm: false
})

const handleFileChange = (file: UploadFile, files: UploadFiles) => {
  fileList.value = [file]
  // 预览图片
  if (file.raw) {
    previewUrl.value = URL.createObjectURL(file.raw)
  }
}

const handleExceed = () => {
  ElMessage.warning('只能上传一张图片')
}

const handleUpload = async () => {
  if (!fileList.value.length) {
    ElMessage.warning('请先选择图片')
    return
  }
  
  uploading.value = true
  result.value = null
  
  try {
    const formData = new FormData()
    formData.append('file', fileList.value[0].raw!)
    formData.append('action_type', form.action_type)
    formData.append('use_llm', form.use_llm.toString())
    
    const res = await analyzeImage(formData)
    result.value = res.data
    ElMessage.success('分析完成')
  } catch (error) {
    console.error('分析失败:', error)
  } finally {
    uploading.value = false
  }
}

const handleReset = () => {
  fileList.value = []
  previewUrl.value = ''
  result.value = null
  uploadRef.value?.clearFiles()
}
</script>

<style scoped>
.page-container {
  max-width: 900px;
}

.result-section {
  margin-top: 20px;
}

.result-item {
  margin-bottom: 15px;
}

.result-item .label {
  font-size: 14px;
  color: #666;
  margin-bottom: 5px;
}

.result-item .value {
  font-size: 24px;
  font-weight: bold;
  color: #409EFF;
}

.ai-analysis {
  margin-top: 20px;
  padding: 15px;
  background: #f5f7fa;
  border-radius: 8px;
}

.ai-analysis h4 {
  margin-bottom: 10px;
}

.ai-analysis p {
  line-height: 1.8;
  color: #666;
}
</style>
