<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <span>视频分析记录</span>
      </template>
      
      <el-table :data="records" v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column label="动作类型" width="120">
          <template #default="{ row }">
            {{ ACTION_TYPES[row.action_type as keyof typeof ACTION_TYPES] }}
          </template>
        </el-table-column>
        <el-table-column label="处理状态" width="120">
          <template #default="{ row }">
            <el-tag v-if="row.status === 2" type="success">已完成</el-tag>
            <el-tag v-else-if="row.status === 3" type="danger">失败</el-tag>
            <el-tag v-else-if="row.status === 1" type="warning">处理中</el-tag>
            <el-tag v-else type="info">等待中</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="进度" width="150">
          <template #default="{ row }">
            <el-progress :percentage="row.progress" />
          </template>
        </el-table-column>
        <el-table-column prop="action_count" label="动作计数" width="100" />
        <el-table-column prop="create_time" label="创建时间" width="180" />
        <el-table-column label="操作" width="200">
          <template #default="{ row }">
            <el-button size="small" @click="viewResult(row)" :disabled="row.status !== 2">
              查看结果
            </el-button>
            <el-button size="small" @click="loadRecords">刷新</el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <el-pagination
        v-model:current-page="page"
        v-model:page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="loadRecords"
        style="margin-top: 20px; justify-content: center;"
      />
    </el-card>
    
    <el-dialog v-model="resultVisible" title="分析结果" width="900px">
      <div v-if="currentRecord">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="动作类型">
            {{ ACTION_TYPES[currentRecord.action_type as keyof typeof ACTION_TYPES] }}
          </el-descriptions-item>
          <el-descriptions-item label="动作计数">
            <el-tag type="success" size="large">{{ currentRecord.action_count }} 次</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="总帧数">
            {{ currentRecord.total_frames }}
          </el-descriptions-item>
          <el-descriptions-item label="处理帧数">
            {{ currentRecord.processed_frames }}
          </el-descriptions-item>
        </el-descriptions>
        
        <div v-if="currentRecord.result_bucket && currentRecord.result_object_key" style="margin-top: 20px;">
          <h4>分析结果视频</h4>
          <video
            controls
            style="max-width: 100%; border-radius: 8px;"
            :src="`/api/file/view/${currentRecord.result_bucket}/${currentRecord.result_object_key}`"
          />
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getVideoRecords } from '@/api/video'
import { ACTION_TYPES, type VideoRecord } from '@/types'

const loading = ref(false)
const records = ref<VideoRecord[]>([])
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)

const resultVisible = ref(false)
const currentRecord = ref<VideoRecord | null>(null)

const loadRecords = async () => {
  loading.value = true
  try {
    const res = await getVideoRecords({
      page: page.value,
      page_size: pageSize.value
    })
    records.value = res.data.list
    total.value = res.data.total
  } catch (error) {
    console.error('加载记录失败:', error)
  } finally {
    loading.value = false
  }
}

const viewResult = (record: VideoRecord) => {
  currentRecord.value = record
  resultVisible.value = true
}

onMounted(() => {
  loadRecords()
})
</script>

<style scoped>
.page-container {
  max-width: 1200px;
}
</style>
