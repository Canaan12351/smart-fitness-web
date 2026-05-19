<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <span>视频动作分析</span>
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
        
        <el-form-item label="帧间隔">
          <el-input-number v-model="form.frame_interval" :min="1" :max="10" />
          <span style="margin-left: 10px; color: #999; font-size: 12px;">
            （间隔越大处理越快，但精度可能降低）
          </span>
        </el-form-item>
        
        <el-form-item label="上传视频">
          <el-upload
            ref="uploadRef"
            :auto-upload="false"
            :limit="1"
            :on-change="handleFileChange"
            :on-exceed="handleExceed"
            accept="video/*"
            drag
          >
            <el-icon class="el-icon--upload"><upload-filled /></el-icon>
            <div class="el-upload__text">
              将文件拖到此处，或<em>点击上传</em>
            </div>
            <template #tip>
              <div class="el-upload__tip">
                支持mp4等视频格式，建议不超过100MB
              </div>
            </template>
          </el-upload>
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
      
      <el-alert
        v-if="uploadSuccess"
        type="success"
        title="视频已上传"
        description="视频正在后台处理中，请稍后在【视频分析记录】中查看结果"
        :closable="false"
        style="margin-top: 20px;"
      />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { ElMessage, type UploadInstance, type UploadFile, type UploadFiles } from 'element-plus'
import { analyzeVideo } from '@/api/video'
import { ACTION_TYPES } from '@/types'

const uploadRef = ref<UploadInstance>()
const uploading = ref(false)
const uploadSuccess = ref(false)
const fileList = ref<UploadFile[]>([])

const form = reactive({
  action_type: '',
  frame_interval: 1
})

const handleFileChange = (file: UploadFile, files: UploadFiles) => {
  fileList.value = [file]
  uploadSuccess.value = false
}

const handleExceed = () => {
  ElMessage.warning('只能上传一个视频')
}

const handleUpload = async () => {
  if (!fileList.value.length) {
    ElMessage.warning('请先选择视频')
    return
  }
  
  uploading.value = true
  uploadSuccess.value = false
  
  try {
    const formData = new FormData()
    formData.append('file', fileList.value[0].raw!)
    formData.append('action_type', form.action_type)
    formData.append('frame_interval', form.frame_interval.toString())
    
    await analyzeVideo(formData)
    uploadSuccess.value = true
    ElMessage.success('视频上传成功，正在后台处理')
    
    // 清空文件
    handleReset()
  } catch (error) {
    console.error('上传失败:', error)
  } finally {
    uploading.value = false
  }
}

const handleReset = () => {
  fileList.value = []
  uploadRef.value?.clearFiles()
}
</script>

<style scoped>
.page-container {
  max-width: 800px;
}
</style>
