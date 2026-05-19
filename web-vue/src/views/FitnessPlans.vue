<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <div style="display: flex; justify-content: space-between;">
          <span>我的健身计划</span>
          <el-button type="primary" @click="createDialogVisible = true">创建计划</el-button>
        </div>
      </template>
      
      <el-table :data="plans" v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="plan_name" label="计划名称" />
        <el-table-column prop="fitness_goal" label="健身目标" width="120" />
        <el-table-column prop="current_weight" label="当前体重" width="100">
          <template #default="{ row }">
            {{ row.current_weight ? row.current_weight + ' kg' : '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="target_weight" label="目标体重" width="100">
          <template #default="{ row }">
            {{ row.target_weight ? row.target_weight + ' kg' : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag v-if="row.status === 0">未开始</el-tag>
            <el-tag v-else-if="row.status === 1" type="success">进行中</el-tag>
            <el-tag v-else type="info">已完成</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="创建时间" width="180" />
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button size="small" @click="viewPlan(row.id)">查看详情</el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <el-pagination
        v-model:current-page="page"
        v-model:page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="loadPlans"
        style="margin-top: 20px; justify-content: center;"
      />
    </el-card>
    
    <!-- 创建计划对话框 -->
    <el-dialog v-model="createDialogVisible" title="创建健身计划" width="600px">
      <el-form :model="createForm" label-width="120px">
        <el-form-item label="计划名称">
          <el-input v-model="createForm.plan_name" placeholder="例如：减脂计划" />
        </el-form-item>
        <el-form-item label="健身目标">
          <el-select v-model="createForm.fitness_goal" placeholder="请选择">
            <el-option label="减脂" value="减脂" />
            <el-option label="增肌" value="增肌" />
            <el-option label="塑形" value="塑形" />
            <el-option label="增强体能" value="增强体能" />
          </el-select>
        </el-form-item>
        <el-form-item label="当前体重(kg)">
          <el-input-number v-model="createForm.current_weight" :min="30" :max="200" />
        </el-form-item>
        <el-form-item label="目标体重(kg)">
          <el-input-number v-model="createForm.target_weight" :min="30" :max="200" />
        </el-form-item>
        <el-form-item label="计划描述">
          <el-input v-model="createForm.description" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="creating" @click="handleCreate">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getFitnessPlans, createFitnessPlan } from '@/api/fitness'
import type { FitnessPlan } from '@/types'

const router = useRouter()

const loading = ref(false)
const plans = ref<FitnessPlan[]>([])
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)

const createDialogVisible = ref(false)
const creating = ref(false)

const createForm = reactive({
  plan_name: '',
  fitness_goal: '',
  current_weight: undefined,
  target_weight: undefined,
  description: ''
})

const loadPlans = async () => {
  loading.value = true
  try {
    const res = await getFitnessPlans({
      page: page.value,
      page_size: pageSize.value
    })
    plans.value = res.data.list
    total.value = res.data.total
  } catch (error) {
    console.error('加载计划失败:', error)
  } finally {
    loading.value = false
  }
}

const handleCreate = async () => {
  if (!createForm.plan_name || !createForm.fitness_goal) {
    ElMessage.warning('请填写必填项')
    return
  }
  
  creating.value = true
  try {
    await createFitnessPlan(createForm)
    ElMessage.success('创建成功')
    createDialogVisible.value = false
    loadPlans()
    // 重置表单
    Object.assign(createForm, {
      plan_name: '',
      fitness_goal: '',
      current_weight: undefined,
      target_weight: undefined,
      description: ''
    })
  } catch (error) {
    console.error('创建失败:', error)
  } finally {
    creating.value = false
  }
}

const viewPlan = (id: number) => {
  // 可以跳转到详情页面或打开对话框查看详情
  ElMessage.info('查看详情功能开发中')
}

onMounted(() => {
  loadPlans()
})
</script>

<style scoped>
.page-container {
  max-width: 1200px;
}
</style>
