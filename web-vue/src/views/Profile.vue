<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <span>个人中心</span>
      </template>
      
      <el-form :model="form" label-width="120px" style="max-width: 600px;">
        <el-form-item label="用户名">
          <el-input v-model="form.username" disabled />
        </el-form-item>
        <el-form-item label="真实姓名">
          <el-input v-model="form.real_name" />
        </el-form-item>
        <el-form-item label="手机号">
          <el-input v-model="form.phone" />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="form.email" />
        </el-form-item>
        <el-form-item label="年龄">
          <el-input-number v-model="form.age" :min="1" :max="120" />
        </el-form-item>
        <el-form-item label="性别">
          <el-radio-group v-model="form.gender">
            <el-radio :label="0">女</el-radio>
            <el-radio :label="1">男</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="身高(cm)">
          <el-input-number v-model="form.height" :min="100" :max="250" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="saving" @click="handleSave">保存</el-button>
          <el-button @click="showPasswordDialog = true">修改密码</el-button>
        </el-form-item>
      </el-form>
    </el-card>
    
    <el-dialog v-model="showPasswordDialog" title="修改密码" width="500px">
      <el-form :model="passwordForm" label-width="120px">
        <el-form-item label="旧密码">
          <el-input v-model="passwordForm.old_password" type="password" />
        </el-form-item>
        <el-form-item label="新密码">
          <el-input v-model="passwordForm.new_password" type="password" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showPasswordDialog = false">取消</el-button>
        <el-button type="primary" @click="handleChangePassword">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getUserInfo, updateUserInfo, changePassword } from '@/api/user'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const saving = ref(false)
const showPasswordDialog = ref(false)

const form = reactive({
  username: '',
  real_name: '',
  phone: '',
  email: '',
  age: undefined,
  gender: undefined,
  height: undefined
})

const passwordForm = reactive({
  old_password: '',
  new_password: ''
})

onMounted(async () => {
  try {
    const res = await getUserInfo()
    Object.assign(form, res.data)
  } catch (error) {
    console.error('加载用户信息失败:', error)
  }
})

const handleSave = async () => {
  saving.value = true
  try {
    await updateUserInfo({
      real_name: form.real_name,
      phone: form.phone,
      email: form.email,
      age: form.age,
      gender: form.gender,
      height: form.height
    })
    ElMessage.success('保存成功')
  } catch (error) {
    console.error('保存失败:', error)
  } finally {
    saving.value = false
  }
}

const handleChangePassword = async () => {
  if (!passwordForm.old_password || !passwordForm.new_password) {
    ElMessage.warning('请填写完整')
    return
  }
  
  try {
    await changePassword(passwordForm)
    ElMessage.success('密码修改成功，请重新登录')
    showPasswordDialog.value = false
    userStore.clearAuth()
    window.location.href = '/login'
  } catch (error) {
    console.error('修改密码失败:', error)
  }
}
</script>

<style scoped>
.page-container {
  max-width: 800px;
}
</style>
