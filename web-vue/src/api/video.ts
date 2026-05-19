import request from './request'
import type { VideoRecord, ApiResponse, PageResult } from '@/types'

// 分析视频
export const analyzeVideo = (formData: FormData) => {
  return request.post<ApiResponse<{ record_id: number; message: string }>>('/video/analyze', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

// 获取视频分析记录列表
export const getVideoRecords = (params: { page: number; page_size: number; action_type?: string }) => {
  return request.get<ApiResponse<PageResult<VideoRecord>>>('/video/records', { params })
}

// 获取视频分析记录详情
export const getVideoRecord = (id: number) => {
  return request.get<ApiResponse<VideoRecord>>(`/video/records/${id}`)
}
