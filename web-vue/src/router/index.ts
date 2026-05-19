import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'Login',
      component: () => import('@/views/Login.vue'),
      meta: { requiresAuth: false }
    },
    {
      path: '/register',
      name: 'Register',
      component: () => import('@/views/Register.vue'),
      meta: { requiresAuth: false }
    },
    {
      path: '/',
      component: () => import('@/views/Layout.vue'),
      redirect: '/dashboard',
      meta: { requiresAuth: true },
      children: [
        {
          path: 'dashboard',
          name: 'Dashboard',
          component: () => import('@/views/Dashboard.vue'),
          meta: { title: '首页' }
        },
        {
          path: 'fitness-plans',
          name: 'FitnessPlans',
          component: () => import('@/views/FitnessPlans.vue'),
          meta: { title: '健身计划' }
        },
        {
          path: 'image-upload',
          name: 'ImageUpload',
          component: () => import('@/views/ImageUpload.vue'),
          meta: { title: '图片动作分析' }
        },
        {
          path: 'image-records',
          name: 'ImageRecords',
          component: () => import('@/views/ImageRecords.vue'),
          meta: { title: '图片分析记录' }
        },
        {
          path: 'video-upload',
          name: 'VideoUpload',
          component: () => import('@/views/VideoUpload.vue'),
          meta: { title: '视频动作分析' }
        },
        {
          path: 'video-records',
          name: 'VideoRecords',
          component: () => import('@/views/VideoRecords.vue'),
          meta: { title: '视频分析记录' }
        },
        {
          path: 'camera-live',
          name: 'CameraLive',
          component: () => import('@/views/CameraLive.vue'),
          meta: { title: '实时检测' }
        },
        {
          path: 'camera-records',
          name: 'CameraRecords',
          component: () => import('@/views/CameraRecords.vue'),
          meta: { title: '实时检测记录' }
        },
        {
          path: 'profile',
          name: 'Profile',
          component: () => import('@/views/Profile.vue'),
          meta: { title: '个人中心' }
        },
        {
          path: 'voice-chat',
          name: 'VoiceChat',
          component: () => import('@/views/VoiceChat.vue'),
          meta: { title: '语音聊天' }
        },
        {
          path: 'admin/users',
          name: 'AdminUsers',
          component: () => import('@/views/admin/UserManagement.vue'),
          meta: { title: '用户管理', requiresAdmin: true }
        }
      ]
    }
  ]
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  
  // 需要登录的页面
  if (to.meta.requiresAuth && !userStore.isLoggedIn()) {
    ElMessage.warning('请先登录')
    next('/login')
    return
  }
  
  // 需要管理员权限的页面
  if (to.meta.requiresAdmin && !userStore.isAdmin()) {
    ElMessage.error('需要管理员权限')
    next('/')
    return
  }
  
  // 已登录用户访问登录页，跳转到首页
  if ((to.path === '/login' || to.path === '/register') && userStore.isLoggedIn()) {
    next('/')
    return
  }
  
  next()
})

export default router
