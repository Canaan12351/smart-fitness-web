<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <span>实时检测记录</span>
      </template>
      
      <el-table :data="records" v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column label="动作类型" width="120">
          <template #default="{ row }">
            {{ ACTION_TYPES[row.action_type as keyof typeof ACTION_TYPES] }}
          </template>
        </el-table-column>
        <el-table-column prop="total_count" label="总计数" width="100" />
        <el-table-column prop="snapshot_count" label="快照数" width="100" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag v-if="row.status === 1" type="success">进行中</el-tag>
            <el-tag v-else type="info">已结束</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="start_time" label="开始时间" width="180" />
        <el-table-column prop="end_time" label="结束时间" width="180" />
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button size="small" @click="viewSnapshots(row)">查看快照</el-button>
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
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getCameraRecords } from '@/api/camera'
import { ACTION_TYPES, type CameraSession } from '@/types'

const loading = ref(false)
const records = ref<CameraSession[]>([])
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)

const loadRecords = async () => {
  loading.value = true
  try {
    const res = await getCameraRecords({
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

const viewSnapshots = (record: CameraSession) => {
  ElMessage.info('快照查看功能开发中')
  // 可以跳转到快照详情页面或打开对话框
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
