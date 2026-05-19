// 用户相关类型
export interface User {
  id: number
  username: string
  real_name?: string
  phone?: string
  email?: string
  avatar_bucket?: string
  avatar_object_key?: string
  role: number
  status: number
  age?: number
  gender?: number
  height?: number
  create_time: string
  update_time: string
}

export interface LoginForm {
  username: string
  password: string
}

export interface RegisterForm {
  username: string
  password: string
  real_name?: string
  phone?: string
  email?: string
}

// 健身计划相关类型
export interface FitnessPlan {
  id: number
  user_id: number
  plan_name: string
  fitness_goal: string
  current_weight?: number
  target_weight?: number
  start_date?: string
  end_date?: string
  status: number
  description?: string
  create_time: string
  update_time: string
}

export interface DietPlan {
  id: number
  fitness_plan_id: number
  user_id: number
  plan_content?: string
  daily_calories?: number
  create_time: string
  update_time: string
}

export interface WeightRecord {
  id: number
  user_id: number
  fitness_plan_id?: number
  weight: number
  record_date: string
  note?: string
  create_time: string
}

// 动作分析相关类型
export interface ImageRecord {
  id: number
  user_id: number
  action_type: string
  original_bucket?: string
  original_object_key?: string
  result_bucket?: string
  result_object_key?: string
  pose_state?: string
  pose_angle?: number
  pose_message?: string
  status: number
  progress: number
  is_standard?: number
  llm_analysis_result?: string
  error_message?: string
  create_time: string
  update_time: string
}

export interface VideoRecord {
  id: number
  user_id: number
  action_type: string
  original_bucket?: string
  original_object_key?: string
  result_bucket?: string
  result_object_key?: string
  action_count: number
  status: number
  progress: number
  frame_interval: number
  total_frames: number
  processed_frames: number
  error_message?: string
  create_time: string
  update_time: string
}

export interface CameraSession {
  id: number
  session_id: string
  user_id: number
  action_type: string
  total_count: number
  snapshot_count: number
  status: number
  start_time: string
  end_time?: string
}

export interface CameraSnapshot {
  id: number
  session_record_id: number
  image_bucket?: string
  image_object_key?: string
  analysis_status: number
  is_standard?: number
  analysis_result?: string
  create_time: string
  update_time: string
}

// 动作类型
export const ACTION_TYPES = {
  push_up: '俯卧撑',
  squat: '深蹲',
  pull_up: '引体向上',
  sit_up: '仰卧起坐',
  bicep_curl: '哑铃弯举',
  shoulder_press: '肩部推举',
  dumbbell_fly: '哑铃飞鸟'
}

// API响应类型
export interface ApiResponse<T = any> {
  code: number
  message: string
  data: T
}

export interface PageResult<T> {
  list: T[]
  total: number
  page: number
  page_size: number
}
