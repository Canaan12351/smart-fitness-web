import request from './request';

/**
 * 语音聊天API
 */
export const voiceChat = async (audio: Blob): Promise<Blob> => {
  const formData = new FormData();
  formData.append('audio', audio);
  
  const response = await request({
    url: '/api/voice/chat',
    method: 'POST',
    data: formData,
    responseType: 'blob'
  });
  
  return response as Blob;
};

/**
 * 文字聊天API
 */
export const textChat = async (query: string): Promise<string> => {
  const response = await request({
    url: '/api/voice/text-chat',
    method: 'POST',
    data: { query }
  });
  
  return response.data.response;
};

/**
 * 清除对话历史API
 */
export const clearChatHistory = async (): Promise<void> => {
  await request({
    url: '/api/voice/clear-history',
    method: 'POST'
  });
};