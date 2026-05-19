import request from './request'
import type { ImageRecord, ApiResponse, PageResult } from '@/types'

// 分析图片
export const analyzeImage = (formData: FormData) => {
  return request.post<ApiResponse<any>>('/image/analyze', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

// 获取图片分析记录列表
export const getImageRecords = (params: { page: number; page_size: number; action_type?: string }) => {
  return request.get<ApiResponse<PageResult<ImageRecord>>>('/image/records', { params })
}

// 获取图片分析记录详情
export const getImageRecord = (id: number) => {
  return request.get<ApiResponse<ImageRecord>>(`/image/records/${id}`)
}
