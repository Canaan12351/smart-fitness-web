<template>
  <div class="dashboard">
    <el-row :gutter="20">
      <el-col :span="6" v-for="item in stats" :key="item.title">
        <el-card class="stat-card">
          <div class="stat-icon" :style="{ background: item.color }">
            <el-icon :size="30"><component :is="item.icon" /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ item.value }}</div>
            <div class="stat-label">{{ item.title }}</div>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>功能导航</span>
          </template>
          <div class="feature-grid">
            <div class="feature-item" @click="navigateTo('/image-upload')">
              <el-icon :size="40"><Picture /></el-icon>
              <div>图片分析</div>
            </div>
            <div class="feature-item" @click="navigateTo('/video-upload')">
              <el-icon :size="40"><VideoCamera /></el-icon>
              <div>视频分析</div>
            </div>
            <div class="feature-item" @click="navigateTo('/camera-live')">
              <el-icon :size="40"><Camera /></el-icon>
              <div>实时检测</div>
            </div>
            <div class="feature-item" @click="navigateTo('/fitness-plans')">
              <el-icon :size="40"><Calendar /></el-icon>
              <div>健身计划</div>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>系统说明</span>
          </template>
          <div class="system-info">
            <h3>支持的动作类型</h3>
            <el-tag v-for="(name, key) in ACTION_TYPES" :key="key" style="margin: 5px;">
              {{ name }}
            </el-tag>
            
            <h3 style="margin-top: 20px;">使用说明</h3>
            <ul>
              <li>图片分析：上传健身动作图片进行姿态识别和评估</li>
              <li>视频分析：上传健身动作视频进行计数和分析</li>
              <li>实时检测：使用摄像头进行实时动作检测和计数</li>
              <li>健身计划：创建和管理个性化健身计划</li>
            </ul>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ACTION_TYPES } from '@/types'

const router = useRouter()

const stats = ref([
  { title: '图片分析', value: 0, icon: 'Picture', color: '#409EFF' },
  { title: '视频分析', value: 0, icon: 'VideoCamera', color: '#67C23A' },
  { title: '实时检测', value: 0, icon: 'Camera', color: '#E6A23C' },
  { title: '健身计划', value: 0, icon: 'Calendar', color: '#F56C6C' }
])

const navigateTo = (path: string) => {
  router.push(path)
}
</script>

<style scoped>
.dashboard {
  max-width: 1200px;
}

.stat-card {
  display: flex;
  align-items: center;
  cursor: pointer;
  transition: all 0.3s;
}

.stat-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  margin-right: 15px;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: #333;
}

.stat-label {
  font-size: 14px;
  color: #999;
  margin-top: 5px;
}

.feature-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

.feature-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 30px;
  background: #f5f7fa;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
}

.feature-item:hover {
  background: #409EFF;
  color: white;
  transform: scale(1.05);
}

.system-info h3 {
  font-size: 16px;
  margin-bottom: 10px;
  color: #333;
}

.system-info ul {
  margin-left: 20px;
  line-height: 2;
}
</style>
