import request from './request'
import type { CameraSession, CameraSnapshot, ApiResponse, PageResult } from '@/types'

// 创建检测会话
export const createCameraSession = (data: { action_type: string }) => {
  return request.post<ApiResponse<{ session_id: string; record_id: number }>>('/camera/sessions', data)
}

// 处理帧
export const processFrame = (sessionId: string, data: { frame: string }) => {
  return request.post<ApiResponse<any>>(`/camera/sessions/${sessionId}/process-frame`, data)
}

// 保存快照
export const saveSnapshot = (sessionId: string, data: { frame: string }) => {
  return request.post<ApiResponse<{ snapshot_id: number; image_url: string }>>(`/camera/sessions/${sessionId}/snapshot`, data)
}

// 结束会话
export const endSession = (sessionId: string) => {
  return request.post<ApiResponse<{ total_count: number }>>(`/camera/sessions/${sessionId}/end`)
}

// 获取摄像头检测记录列表
export const getCameraRecords = (params: { page: number; page_size: number }) => {
  return request.get<ApiResponse<PageResult<CameraSession>>>('/camera/records', { params })
}

// 获取会话快照列表
export const getSessionSnapshots = (recordId: number) => {
  return request.get<ApiResponse<{ session: CameraSession; snapshots: CameraSnapshot[] }>>(`/camera/records/${recordId}/snapshots`)
}
