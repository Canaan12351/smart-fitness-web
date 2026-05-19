<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <span>实时动作检测</span>
      </template>
      
      <el-form v-if="!sessionActive" :model="form" label-width="120px">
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
        
        <el-form-item>
          <el-button type="primary" :disabled="!form.action_type" @click="startSession">
            开始检测
          </el-button>
        </el-form-item>
      </el-form>
      
      <div v-if="sessionActive" class="camera-section">
        <div class="video-container">
          <video ref="videoRef" autoplay style="display: none;"></video>
          <canvas ref="canvasRef" style="max-width: 100%; border-radius: 8px;"></canvas>
        </div>
        
        <div class="stats">
          <el-statistic title="动作计数" :value="count" />
          <el-tag :type="stateColor" size="large">{{ state }}</el-tag>
        </div>
        
        <div class="controls">
          <el-button type="success" @click="saveSnapshot">保存快照</el-button>
          <el-button type="danger" @click="stopSession">结束检测</el-button>
        </div>
      </div>
      
      <el-alert
        v-if="error"
        type="error"
        :title="error"
        :closable="false"
        style="margin-top: 20px;"
      />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { createCameraSession, processFrame, saveSnapshot as apiSaveSnapshot, endSession } from '@/api/camera'
import { ACTION_TYPES } from '@/types'

const form = ref({
  action_type: ''
})

const sessionActive = ref(false)
const sessionId = ref('')
const videoRef = ref<HTMLVideoElement>()
const canvasRef = ref<HTMLCanvasElement>()
const count = ref(0)
const state = ref('up')
const error = ref('')
const mediaStream = ref<MediaStream | null>(null)

const stateColor = computed(() => {
  return state.value === 'down' ? 'success' : 'info'
})

let processingInterval: any = null

const startSession = async () => {
  try {
    // 创建会话
    const res = await createCameraSession({ action_type: form.value.action_type })
    sessionId.value = res.data.session_id
    sessionActive.value = true
    
    // 启动摄像头
    const stream = await navigator.mediaDevices.getUserMedia({ video: true })
    mediaStream.value = stream
    
    if (videoRef.value) {
      videoRef.value.srcObject = stream
    }
    
    // 开始处理帧
    processingInterval = setInterval(captureAndProcess, 200) // 每200ms处理一帧
    
    ElMessage.success('检测会话已启动')
  } catch (err: any) {
    error.value = err.message || '启动摄像头失败'
    console.error('启动失败:', err)
  }
}

const captureAndProcess = async () => {
  if (!videoRef.value || !canvasRef.value) return
  
  const video = videoRef.value
  const canvas = canvasRef.value
  
  // 设置canvas尺寸
  canvas.width = video.videoWidth
  canvas.height = video.videoHeight
  
  // 绘制当前帧到canvas
  const ctx = canvas.getContext('2d')
  if (!ctx) return
  
  ctx.drawImage(video, 0, 0, canvas.width, canvas.height)
  
  // 获取base64图像
  const frameData = canvas.toDataURL('image/jpeg', 0.8)
  
  // 发送到后端处理
  try {
    const res = await processFrame(sessionId.value, { frame: frameData })
    
    if (res.data.detected) {
      count.value = res.data.count
      state.value = res.data.state
      
      // 显示处理后的图像
      if (res.data.frame) {
        const img = new Image()
        img.onload = () => {
          ctx.drawImage(img, 0, 0, canvas.width, canvas.height)
        }
        img.src = res.data.frame
      }
    }
  } catch (err) {
    console.error('处理帧失败:', err)
  }
}

const saveSnapshot = async () => {
  if (!canvasRef.value) return
  
  const frameData = canvasRef.value.toDataURL('image/jpeg', 0.9)
  
  try {
    await apiSaveSnapshot(sessionId.value, { frame: frameData })
    ElMessage.success('快照已保存')
  } catch (err) {
    console.error('保存快照失败:', err)
  }
}

const stopSession = async () => {
  // 停止处理
  if (processingInterval) {
    clearInterval(processingInterval)
  }
  
  // 停止摄像头
  if (mediaStream.value) {
    mediaStream.value.getTracks().forEach(track => track.stop())
  }
  
  // 结束会话
  try {
    await endSession(sessionId.value)
    ElMessage.success(`检测结束，共完成 ${count.value} 次动作`)
  } catch (err) {
    console.error('结束会话失败:', err)
  }
  
  sessionActive.value = false
  count.value = 0
  state.value = 'up'
}
</script>

<style scoped>
.page-container {
  max-width: 900px;
}

.camera-section {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.video-container {
  text-align: center;
}

.stats {
  display: flex;
  justify-content: space-around;
  align-items: center;
  padding: 20px;
  background: #f5f7fa;
  border-radius: 8px;
}

.controls {
  display: flex;
  justify-content: center;
  gap: 10px;
}
</style>
