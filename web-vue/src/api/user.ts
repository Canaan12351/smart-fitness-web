import request from './request'
import type { LoginForm, RegisterForm, User, ApiResponse, PageResult } from '@/types'

// 用户登录
export const login = (data: LoginForm) => {
  return request.post<ApiResponse<{ token: string; user: User }>>('/user/login', data)
}

// 用户注册
export const register = (data: RegisterForm) => {
  return request.post<ApiResponse<{ user_id: number }>>('/user/register', data)
}

// 获取用户信息
export const getUserInfo = () => {
  return request.get<ApiResponse<User>>('/user/info')
}

// 更新用户信息
export const updateUserInfo = (data: Partial<User>) => {
  return request.put<ApiResponse>('/user/update', data)
}

// 修改密码
export const changePassword = (data: { old_password: string; new_password: string }) => {
  return request.put<ApiResponse>('/user/change-password', data)
}

// 获取用户列表（管理员）
export const getUserList = (params: { page: number; page_size: number; keyword?: string }) => {
  return request.get<ApiResponse<PageResult<User>>>('/user/list', { params })
}

// 更新用户状态（管理员）
export const updateUserStatus = (data: { user_id: number; status: number }) => {
  return request.put<ApiResponse>('/user/update-status', data)
}
