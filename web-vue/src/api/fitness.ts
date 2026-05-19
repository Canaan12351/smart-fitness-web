import request from './request'
import type { FitnessPlan, DietPlan, WeightRecord, ApiResponse, PageResult } from '@/types'

// 获取健身计划列表
export const getFitnessPlans = (params: { page: number; page_size: number }) => {
  return request.get<ApiResponse<PageResult<FitnessPlan>>>('/fitness/plans', { params })
}

// 创建健身计划
export const createFitnessPlan = (data: Partial<FitnessPlan>) => {
  return request.post<ApiResponse<{ plan_id: number }>>('/fitness/plans', data)
}

// 获取健身计划详情
export const getFitnessPlan = (id: number) => {
  return request.get<ApiResponse<FitnessPlan & { diet_plan?: DietPlan; weight_records?: WeightRecord[] }>>(`/fitness/plans/${id}`)
}

// 创建饮食计划
export const createDietPlan = (data: { fitness_plan_id: number }) => {
  return request.post<ApiResponse<{ diet_plan_id: number; plan_content: string; daily_calories: number }>>('/fitness/diet-plans', data)
}

// 创建体重记录
export const createWeightRecord = (data: Partial<WeightRecord>) => {
  return request.post<ApiResponse<{ record_id: number }>>('/fitness/weight-records', data)
}
