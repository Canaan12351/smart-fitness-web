<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <div style="display: flex; justify-content: space-between; align-items: center;">
          <span>图片分析记录</span>
          <el-select v-model="actionTypeFilter" placeholder="筛选动作类型" clearable style="width: 200px;" @change="loadRecords">
            <el-option
              v-for="(name, key) in ACTION_TYPES"
              :key="key"
              :label="name"
              :value="key"
            />
          </el-select>
        </div>
      </template>
      
      <el-table :data="records" v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column label="动作类型" width="120">
          <template #default="{ row }">
            {{ ACTION_TYPES[row.action_type as keyof typeof ACTION_TYPES] }}
          </template>
        </el-table-column>
        <el-table-column label="分析结果" width="120">
          <template #default="{ row }">
            <el-tag v-if="row.status === 2" type="success">已完成</el-tag>
            <el-tag v-else-if="row.status === 3" type="danger">失败</el-tag>
            <el-tag v-else type="info">处理中</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="pose_angle" label="角度" width="100" />
        <el-table-column label="是否标准" width="100">
          <template #default="{ row }">
            <el-tag v-if="row.is_standard === 1" type="success">标准</el-tag>
            <el-tag v-else-if="row.is_standard === 0" type="warning">待改进</el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="创建时间" width="180" />
        <el-table-column label="操作" fixed="right" width="200">
          <template #default="{ row }">
            <el-button size="small" @click="viewDetail(row)">查看详情</el-button>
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
    
    <el-dialog v-model="detailVisible" title="分析详情" width="800px">
      <div v-if="currentRecord">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="动作类型">
            {{ ACTION_TYPES[currentRecord.action_type as keyof typeof ACTION_TYPES] }}
          </el-descriptions-item>
          <el-descriptions-item label="关键角度">
            {{ currentRecord.pose_angle }}°
          </el-descriptions-item>
          <el-descriptions-item label="动作状态">
            {{ currentRecord.pose_state }}
          </el-descriptions-item>
          <el-descriptions-item label="是否标准">
            <el-tag v-if="currentRecord.is_standard === 1" type="success">标准</el-tag>
            <el-tag v-else-if="currentRecord.is_standard === 0" type="warning">待改进</el-tag>
            <span v-else>-</span>
          </el-descriptions-item>
        </el-descriptions>
        
        <div v-if="currentRecord.result_bucket && currentRecord.result_object_key" style="margin-top: 20px;">
          <h4>分析结果图片</h4>
          <img :src="`/api/file/view/${currentRecord.result_bucket}/${currentRecord.result_object_key}`" style="max-width: 100%; border-radius: 8px;" />
        </div>
        
        <div v-if="currentRecord.llm_analysis_result" style="margin-top: 20px;">
          <h4>AI分析结果</h4>
          <p style="line-height: 1.8;">{{ currentRecord.llm_analysis_result }}</p>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getImageRecords } from '@/api/image'
import { ACTION_TYPES, type ImageRecord } from '@/types'

const loading = ref(false)
const records = ref<ImageRecord[]>([])
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const actionTypeFilter = ref('')

const detailVisible = ref(false)
const currentRecord = ref<ImageRecord | null>(null)

const loadRecords = async () => {
  loading.value = true
  try {
    const res = await getImageRecords({
      page: page.value,
      page_size: pageSize.value,
      action_type: actionTypeFilter.value
    })
    records.value = res.data.list
    total.value = res.data.total
  } catch (error) {
    console.error('加载记录失败:', error)
  } finally {
    loading.value = false
  }
}

const viewDetail = (record: ImageRecord) => {
  currentRecord.value = record
  detailVisible.value = true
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
