<template>
  <div class="voice-chat-container">
    <div class="chat-header">
      <h2>AI健身健康顾问</h2>
      <p>实时语音聊天，随时咨询健身和健康问题</p>
    </div>
    
    <div class="chat-history" ref="chatHistory">
      <div 
        v-for="(message, index) in messages" 
        :key="index"
        :class="['message', message.type]"
      >
        <div class="message-content">
          <p>{{ message.text }}</p>
          <div class="message-actions" v-if="message.type === 'ai'">
            <button @click="playAudio(message.audio)" class="play-btn">
              <span class="icon">🔊</span>
            </button>
          </div>
        </div>
        <div class="message-time">{{ message.time }}</div>
      </div>
    </div>
    
    <div class="chat-input">
      <button 
        @mousedown="startRecording"
        @mouseup="stopRecording"
        @mouseleave="stopRecording"
        :class="['record-btn', { recording: isRecording }]"
        :disabled="isProcessing"
      >
        <span class="icon">{{ isRecording ? '⏹️' : '🎤' }}</span>
        <span>{{ isRecording ? '松开结束' : '按住说话' }}</span>
      </button>
      
      <div class="text-input-area">
        <input 
          v-model="textQuery"
          type="text"
          placeholder="输入文字问题..."
          @keyup.enter="sendTextMessage"
          :disabled="isProcessing"
        />
        <button 
          @click="sendTextMessage"
          :disabled="!textQuery.trim() || isProcessing"
          class="send-btn"
        >
          发送
        </button>
      </div>
    </div>
    
    <div class="chat-footer">
      <button @click="clearHistory" class="clear-btn">
        清除历史
      </button>
      <span class="status" :class="{ processing: isProcessing }">
        {{ isProcessing ? '处理中...' : '就绪' }}
      </span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch, onUnmounted } from 'vue';
import { voiceChat, textChat, clearChatHistory } from '../api/voice';
import { io, Socket } from 'socket.io-client';

// 状态管理
const messages = ref<Array<{
  type: 'user' | 'ai';
  text: string;
  audio?: Blob;
  time: string;
}>>([]);
const isRecording = ref(false);
const isProcessing = ref(false);
const textQuery = ref('');
const chatHistory = ref<HTMLElement | null>(null);
const socket = ref<Socket | null>(null);

// 录音相关
let mediaRecorder: MediaRecorder | null = null;
let audioChunks: Blob[] = [];

// 阿里云语音识别相关
let mediaStream: MediaStream | null = null;
let audioContext: AudioContext | null = null;
let mediaStreamSource: MediaStreamAudioSourceNode | null = null;
let scriptProcessor: ScriptProcessorNode | null = null;
let websocket: WebSocket | null = null;
let audioBuffer: Float32Array[] = [];
let hasMicrophonePermission = false;

// 初始化
onMounted(async () => {
  // 初始化SocketIO，添加重连和错误处理
  socket.value = io('http://localhost:5041', {
    reconnection: true,
    reconnectionAttempts: 5,
    reconnectionDelay: 1000,
    timeout: 20000,
    transports: ['websocket'] // 强制使用WebSocket传输
  });
  
  // 连接事件
  socket.value.on('connect', () => {
    console.log('WebSocket连接成功');
    messages.value.push({
      type: 'ai',
      text: '连接成功！有什么健身或健康问题可以问我？',
      time: getCurrentTime()
    });
  });
  
  // 连接错误事件
  socket.value.on('connect_error', (error) => {
    console.error('WebSocket连接错误:', error);
    messages.value.push({
      type: 'ai',
      text: '连接服务器失败，将使用备用方式处理消息',
      time: getCurrentTime()
    });
  });
  
  // 重连事件
  socket.value.on('reconnect', (attemptNumber) => {
    console.log(`WebSocket重连成功，尝试次数: ${attemptNumber}`);
    messages.value.push({
      type: 'ai',
      text: '重新连接成功！',
      time: getCurrentTime()
    });
  });
  
  // AI响应事件
  socket.value.on('ai_response', (data) => {
    isProcessing.value = false;
    
    // 处理音频数据
    let audioBlob = undefined;
    if (data.audio) {
      // 将base64编码的音频数据转换为Blob
      const binaryString = atob(data.audio);
      const binaryLen = binaryString.length;
      const bytes = new Uint8Array(binaryLen);
      for (let i = 0; i < binaryLen; i++) {
        bytes[i] = binaryString.charCodeAt(i);
      }
      audioBlob = new Blob([bytes], { type: 'audio/wav' });
      
      // 自动播放音频
      if (audioBlob) {
        playAudio(audioBlob);
      } else {
        // 降级到浏览器内置语音合成
        speakText(data.text);
      }
    } else {
      // 直接使用浏览器内置语音合成
      speakText(data.text);
    }
    
    messages.value.push({
      type: 'ai',
      text: data.text,
      audio: audioBlob,
      time: getCurrentTime()
    });
  });
  
  // 错误事件
  socket.value.on('error', (data) => {
    isProcessing.value = false;
    messages.value.push({
      type: 'ai',
      text: data.message || '处理失败，请重试',
      time: getCurrentTime()
    });
  });
  
  // 历史记录清除事件
  socket.value.on('history_cleared', (data) => {
    console.log('历史记录已清除:', data);
  });
  
  // 添加欢迎消息
  messages.value.push({
    type: 'ai',
    text: '你好！我是你的AI健身健康顾问，有什么可以帮你的吗？',
    audio: undefined,
    time: getCurrentTime()
  });
  
  // 初始化时请求麦克风权限
  try {
    mediaStream = await navigator.mediaDevices.getUserMedia({ audio: true });
    console.log('麦克风权限已获取');
    hasMicrophonePermission = true;
  } catch (error) {
    console.error('获取麦克风权限失败:', error);
  }
});

// 组件卸载时关闭Socket连接
onUnmounted(() => {
  if (socket.value) {
    socket.value.disconnect();
  }
});

// 监听消息变化，自动滚动到底部
watch(messages, () => {
  scrollToBottom();
}, { deep: true });

// 获取当前时间
function getCurrentTime(): string {
  const now = new Date();
  return now.toLocaleTimeString('zh-CN', { 
    hour: '2-digit', 
    minute: '2-digit' 
  });
}

// 滚动到底部
function scrollToBottom() {
  setTimeout(() => {
    if (chatHistory.value) {
      chatHistory.value.scrollTop = chatHistory.value.scrollHeight;
    }
  }, 100);
}

// 开始录音
async function startRecording() {
  try {
    // 检查是否已经有麦克风权限
    if (!mediaStream && !hasMicrophonePermission) {
      // 获取麦克风权限
      mediaStream = await navigator.mediaDevices.getUserMedia({ audio: true });
      console.log('麦克风权限已获取');
      hasMicrophonePermission = true;
    } else if (!mediaStream) {
      // 已经有权限但mediaStream为null，重新获取
      try {
        mediaStream = await navigator.mediaDevices.getUserMedia({ audio: true });
        console.log('重新获取麦克风流成功');
      } catch (error) {
        console.error('重新获取麦克风流失败:', error);
        throw new Error('无法获取麦克风流');
      }
    }
    
    // 添加用户消息
    messages.value.push({
      type: 'user',
      text: '正在聆听...',
      time: getCurrentTime()
    });
    
    // 连接阿里云语音识别WebSocket
    await connectToAliyunASR();
    
    // 开始音频处理
    startAudioProcessing();
    
    isRecording.value = true;
    isProcessing.value = true;
  } catch (error) {
    console.error('录音权限被拒绝:', error);
    alert('请允许麦克风权限以进行语音聊天');
    isProcessing.value = false;
  }
}

// 停止录音
function stopRecording() {
  if (isRecording.value) {
    // 停止音频处理
    stopAudioProcessing();
    
    // 关闭WebSocket连接
    if (websocket) {
      websocket.close();
      websocket = null;
    }
    
    isRecording.value = false;
  }
}

// 连接阿里云语音识别WebSocket
async function connectToAliyunASR() {
  // 阿里云语音识别WebSocket URL
  const apiKey = 'your-dashscope-api-key'; // 请替换为实际的API Key
  const url = `wss://dashscope.aliyuncs.com/api-ws/v1/inference?api_key=${apiKey}`;
  
  return new Promise((resolve, reject) => {
    websocket = new WebSocket(url);
    
    websocket.onopen = () => {
      console.log('WebSocket连接成功');
      
      // 发送初始化请求
      const initRequest = {
        "task": "run",
        "parameters": {
          "model": "fun-asr-realtime",
          "audio": {
            "format": "pcm",
            "sample_rate": 16000
          }
        }
      };
      
      websocket?.send(JSON.stringify(initRequest));
      resolve(null);
    };
    
    websocket.onmessage = (event) => {
      const response = JSON.parse(event.data);
      
      if (response.output && response.output.text) {
        const transcript = response.output.text;
        
        // 更新用户消息
        messages.value[messages.value.length - 1].text = transcript;
        
        // 处理识别结果
        processRecognizedText(transcript);
      }
    };
    
    websocket.onerror = (error) => {
      console.error('WebSocket错误:', error);
      reject(error);
    };
    
    websocket.onclose = () => {
      console.log('WebSocket连接关闭');
    };
  });
}

// 开始音频处理
function startAudioProcessing() {
  if (!mediaStream) return;
  
  // 创建音频上下文
  audioContext = new (window.AudioContext || (window as any).webkitAudioContext)();
  
  // 创建媒体流源
  mediaStreamSource = audioContext.createMediaStreamSource(mediaStream);
  
  // 创建脚本处理器
  scriptProcessor = audioContext.createScriptProcessor(4096, 1, 1);
  
  // 音频处理回调
  scriptProcessor.onaudioprocess = (event) => {
    const inputData = event.inputBuffer.getChannelData(0);
    
    // 转换为16位PCM格式
    const pcmData = float32ToInt16(inputData);
    
    // 发送音频数据到WebSocket
    if (websocket && websocket.readyState === WebSocket.OPEN) {
      websocket.send(pcmData);
    }
  };
  
  // 连接音频处理节点
  mediaStreamSource.connect(scriptProcessor);
  scriptProcessor.connect(audioContext.destination);
}

// 停止音频处理
function stopAudioProcessing() {
  if (scriptProcessor) {
    scriptProcessor.disconnect();
    scriptProcessor = null;
  }
  
  if (mediaStreamSource) {
    mediaStreamSource.disconnect();
    mediaStreamSource = null;
  }
  
  if (audioContext) {
    audioContext.close();
    audioContext = null;
  }
  
  // 不停止媒体流，这样下次录音时就不需要重新请求权限
  // if (mediaStream) {
  //   mediaStream.getTracks().forEach(track => track.stop());
  //   mediaStream = null;
  // }
}

// 将Float32Array转换为Int16Array
function float32ToInt16(buffer: Float32Array): ArrayBuffer {
  const l = buffer.length;
  const result = new Int16Array(l);
  for (let i = 0; i < l; i++) {
    const s = Math.max(-1, Math.min(1, buffer[i]));
    result[i] = s < 0 ? s * 0x8000 : s * 0x7FFF;
  }
  return result.buffer;
}

// 处理识别后的文字
async function processRecognizedText(text: string) {
  try {
    // 通过WebSocket发送文字消息
    if (socket.value) {
      socket.value.emit('text_message', {
        text: text
      });
    } else {
      //  fallback到HTTP请求
      const response = await textChat(text);
      
      // 生成语音响应
      let audioBlob = undefined;
      try {
        // 使用浏览器的SpeechSynthesis API进行语音合成
        await speakText(response);
      } catch (error) {
        console.error('语音合成错误:', error);
      }
      
      messages.value.push({
        type: 'ai',
        text: response,
        audio: audioBlob,
        time: getCurrentTime()
      });
      isProcessing.value = false;
    }
  } catch (error) {
    console.error('处理识别结果失败:', error);
    messages.value.push({
      type: 'ai',
      text: '抱歉，处理失败，请重试',
      time: getCurrentTime()
    });
    isProcessing.value = false;
  }
}

// 发送文字消息
async function sendTextMessage() {
  const query = textQuery.value.trim();
  if (!query || isProcessing.value) return;
  
  isProcessing.value = true;
  
  try {
    // 添加用户消息
    messages.value.push({
      type: 'user',
      text: query,
      time: getCurrentTime()
    });
    
    // 清空输入框
    textQuery.value = '';
    
    // 通过WebSocket发送文字消息
    if (socket.value) {
      socket.value.emit('text_message', {
        text: query
      });
    } else {
      //  fallback到HTTP请求
      const response = await textChat(query);
      
      // 生成语音响应
      let audioBlob = undefined;
      try {
        // 使用浏览器的SpeechSynthesis API进行语音合成
        await speakText(response);
      } catch (error) {
        console.error('语音合成错误:', error);
      }
      
      messages.value.push({
        type: 'ai',
        text: response,
        audio: audioBlob,
        time: getCurrentTime()
      });
      isProcessing.value = false;
    }
  } catch (error) {
    console.error('文字消息处理失败:', error);
    messages.value.push({
      type: 'ai',
      text: '抱歉，消息处理失败，请重试',
      time: getCurrentTime()
    });
    isProcessing.value = false;
  }
}

// 检查浏览器是否支持语音合成
function checkSpeechSupport() {
  if (!('speechSynthesis' in window)) {
    console.error('您的浏览器不支持语音合成功能');
    return false;
  }
  return true;
}

// 获取可用语音列表
function getAvailableVoices() {
  return new Promise((resolve) => {
    if (!checkSpeechSupport()) {
      resolve([]);
      return;
    }
    
    const voices = window.speechSynthesis.getVoices();
    if (voices.length > 0) {
      resolve(voices);
    } else {
      // 等待voiceschanged事件
      window.speechSynthesis.onvoiceschanged = () => {
        resolve(window.speechSynthesis.getVoices());
      };
    }
  });
}

// 播放音频
function playAudio(audioBlob?: Blob) {
  console.log('playAudio called with audioBlob:', audioBlob);
  if (!audioBlob) {
    console.log('No audioBlob provided');
    return;
  }
  
  console.log('AudioBlob size:', audioBlob.size);
  console.log('AudioBlob type:', audioBlob.type);
  
  const audioUrl = URL.createObjectURL(audioBlob);
  console.log('Created audio URL:', audioUrl);
  
  const audio = new Audio(audioUrl);
  audio.play().then(() => {
    console.log('Audio started playing');
  }).catch(error => {
    console.error('Error playing audio:', error);
    // 降级到浏览器内置语音合成
    fallbackToSpeechSynthesis(audioBlob);
  });
  
  // 播放结束后释放URL
  audio.onended = () => {
    console.log('Audio ended');
    URL.revokeObjectURL(audioUrl);
  };
}

// 降级到浏览器内置语音合成
async function fallbackToSpeechSynthesis(audioBlob: Blob) {
  try {
    // 尝试将音频Blob转换为文本（这里只是示例，实际需要音频转文字API）
    console.log('Falling back to speech synthesis');
  } catch (error) {
    console.error('Fallback failed:', error);
  }
}

// 使用浏览器内置语音合成
async function speakText(text: string) {
  if (!checkSpeechSupport()) {
    console.error('Speech synthesis not supported');
    return;
  }
  
  try {
    // 取消之前的语音
    window.speechSynthesis.cancel();
    
    // 获取可用语音
    const voices = await getAvailableVoices();
    console.log('Available voices:', voices);
    
    // 选择中文语音
    let chineseVoice = voices.find(voice => 
      voice.lang === 'zh-CN' || voice.lang === 'zh' || voice.lang === 'zh-Hans'
    );
    
    // 如果没有找到中文语音，使用默认语音
    if (!chineseVoice) {
      chineseVoice = voices[0];
      console.warn('No Chinese voice found, using default:', chineseVoice);
    }
    
    // 创建语音实例
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = 'zh-CN';
    utterance.rate = 1.0;
    utterance.pitch = 1.0;
    utterance.volume = 1.0;
    
    // 设置语音
    if (chineseVoice) {
      utterance.voice = chineseVoice;
    }
    
    // 错误处理
    utterance.onerror = (event) => {
      console.error('Speech synthesis error:', event);
    };
    
    // 播放语音
    window.speechSynthesis.speak(utterance);
    console.log('Speech synthesis started');
  } catch (error) {
    console.error('Error in speech synthesis:', error);
  }
}

// 清除历史记录
async function clearHistory() {
  try {
    // 通过WebSocket发送清除历史记录请求
    if (socket.value) {
      socket.value.emit('clear_history');
    } else {
      //  fallback到HTTP请求
      await clearChatHistory();
    }
    
    // 清空本地消息
    messages.value = [];
    // 添加欢迎消息
    messages.value.push({
      type: 'ai',
      text: '你好！我是你的AI健身健康顾问，有什么可以帮你的吗？',
      time: getCurrentTime()
    });
  } catch (error) {
    console.error('清除历史记录失败:', error);
  }
}
</script>

<style scoped>
/* 全局变量 */
:root {
  --primary-color: #4CAF50;
  --primary-dark: #388E3C;
  --primary-light: #81C784;
  --secondary-color: #FF9800;
  --secondary-light: #FFB74D;
  --text-color: #333;
  --text-light: #666;
  --background-color: #f8f9fa;
  --card-background: #ffffff;
  --border-color: #e0e0e0;
  --shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  --shadow-hover: 0 4px 15px rgba(0, 0, 0, 0.15);
  --border-radius: 18px;
  --transition: all 0.3s ease;
}

.voice-chat-container {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background-color: var(--background-color);
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}

/* 聊天头部 */
.chat-header {
  background: linear-gradient(135deg, var(--primary-color) 0%, var(--primary-dark) 100%);
  color: white;
  padding: 24px;
  text-align: center;
  box-shadow: var(--shadow);
  position: relative;
  overflow: hidden;
}

.chat-header::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-image: url('data:image/svg+xml,%3Csvg width="60" height="60" viewBox="0 0 60 60" xmlns="http://www.w3.org/2000/svg"%3E%3Cg fill="none" fill-rule="evenodd"%3E%3Cg fill="%23ffffff" fill-opacity="0.1"%3E%3Cpath d="M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z"/%3E%3C/g%3E%3C/g%3E%3C/svg%3E');
  opacity: 0.3;
}

.chat-header h2 {
  margin: 0 0 12px 0;
  font-size: 28px;
  font-weight: 700;
  position: relative;
  z-index: 1;
}

.chat-header p {
  margin: 0;
  font-size: 16px;
  opacity: 0.9;
  position: relative;
  z-index: 1;
}

/* 聊天历史 */
.chat-history {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 20px;
  background-color: var(--background-color);
}

/* 消息样式 */
.message {
  max-width: 80%;
  padding: 16px 20px;
  border-radius: var(--border-radius);
  position: relative;
  box-shadow: var(--shadow);
  transition: var(--transition);
  animation: messageSlide 0.3s ease-out forwards;
}

@keyframes messageSlide {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.message:hover {
  box-shadow: var(--shadow-hover);
  transform: translateY(-1px);
}

.message.user {
  align-self: flex-end;
  background: linear-gradient(135deg, #E3F2FD 0%, #BBDEFB 100%);
  border-bottom-right-radius: 4px;
}

.message.ai {
  align-self: flex-start;
  background: var(--card-background);
  border-bottom-left-radius: 4px;
  border-left: 4px solid var(--primary-color);
}

.message-content {
  display: flex;
  align-items: flex-end;
  gap: 12px;
}

.message-content p {
  margin: 0;
  line-height: 1.5;
  word-break: break-word;
  font-size: 16px;
  color: var(--text-color);
}

/* 消息动作按钮 */
.message-actions {
  display: flex;
  gap: 8px;
  align-items: center;
}

.play-btn {
  background: none;
  border: none;
  cursor: pointer;
  padding: 8px;
  border-radius: 50%;
  transition: var(--transition);
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: rgba(0, 0, 0, 0.05);
}

.play-btn:hover {
  background-color: var(--primary-light);
  transform: scale(1.1);
}

.play-btn:active {
  transform: scale(0.95);
}

.icon {
  font-size: 20px;
  transition: var(--transition);
}

.play-btn:hover .icon {
  color: var(--primary-color);
}

/* 消息时间 */
.message-time {
  font-size: 12px;
  color: var(--text-light);
  margin-top: 8px;
  text-align: right;
  opacity: 0.7;
}

.message.ai .message-time {
  text-align: left;
}

/* 聊天输入区域 */
.chat-input {
  padding: 24px;
  background-color: var(--card-background);
  border-top: 1px solid var(--border-color);
  display: flex;
  flex-direction: column;
  gap: 16px;
  box-shadow: 0 -2px 10px rgba(0, 0, 0, 0.05);
}

/* 录音按钮 */
.record-btn {
  background: linear-gradient(135deg, var(--primary-color) 0%, var(--primary-dark) 100%);
  color: white;
  border: none;
  border-radius: 50px;
  padding: 18px 24px;
  font-size: 18px;
  font-weight: 600;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  transition: var(--transition);
  box-shadow: 0 2px 8px rgba(76, 175, 80, 0.3);
}

.record-btn:hover {
  transform: translateY(-3px);
  box-shadow: 0 6px 15px rgba(76, 175, 80, 0.4);
}

.record-btn.recording {
  background: linear-gradient(135deg, #f44336 0%, #d32f2f 100%);
  animation: pulse 1.5s infinite;
  box-shadow: 0 2px 8px rgba(244, 67, 54, 0.3);
}

.record-btn.recording:hover {
  box-shadow: 0 6px 15px rgba(244, 67, 54, 0.4);
}

@keyframes pulse {
  0% {
    box-shadow: 0 0 0 0 rgba(244, 67, 54, 0.7);
  }
  70% {
    box-shadow: 0 0 0 12px rgba(244, 67, 54, 0);
  }
  100% {
    box-shadow: 0 0 0 0 rgba(244, 67, 54, 0);
  }
}

.record-btn:disabled {
  background-color: #e0e0e0;
  cursor: not-allowed;
  transform: none;
  box-shadow: none;
  opacity: 0.7;
}

/* 文字输入区域 */
.text-input-area {
  display: flex;
  gap: 12px;
  align-items: center;
}

.text-input-area input {
  flex: 1;
  padding: 14px 20px;
  border: 2px solid var(--border-color);
  border-radius: 30px;
  font-size: 16px;
  outline: none;
  transition: var(--transition);
  background-color: var(--background-color);
}

.text-input-area input:focus {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px rgba(76, 175, 80, 0.1);
  background-color: white;
}

/* 发送按钮 */
.send-btn {
  background: linear-gradient(135deg, var(--secondary-color) 0%, #F57C00 100%);
  color: white;
  border: none;
  border-radius: 30px;
  padding: 14px 24px;
  cursor: pointer;
  font-weight: 600;
  font-size: 16px;
  transition: var(--transition);
  box-shadow: 0 2px 8px rgba(255, 152, 0, 0.3);
}

.send-btn:hover:not(:disabled) {
  background: linear-gradient(135deg, #F57C00 0%, #E65100 100%);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(255, 152, 0, 0.4);
}

.send-btn:active:not(:disabled) {
  transform: translateY(0);
}

.send-btn:disabled {
  background-color: #e0e0e0;
  cursor: not-allowed;
  box-shadow: none;
  opacity: 0.7;
}

/* 聊天底部 */
.chat-footer {
  padding: 12px 24px;
  background-color: var(--card-background);
  border-top: 1px solid var(--border-color);
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 14px;
}

/* 清除历史按钮 */
.clear-btn {
  background: none;
  border: 1px solid var(--border-color);
  border-radius: 24px;
  padding: 8px 18px;
  cursor: pointer;
  font-size: 14px;
  transition: var(--transition);
  color: var(--text-light);
}

.clear-btn:hover {
  background-color: var(--primary-light);
  border-color: var(--primary-color);
  color: white;
  transform: translateY(-1px);
}

/* 状态指示 */
.status {
  color: var(--text-light);
  font-weight: 500;
  display: flex;
  align-items: center;
  gap: 8px;
}

.status::before {
  content: '';
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background-color: #4CAF50;
  animation: statusPulse 2s infinite;
}

.status.processing {
  color: var(--primary-color);
}

.status.processing::before {
  background-color: var(--primary-color);
  animation: statusPulse 1s infinite;
}

@keyframes statusPulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}

/* 滚动条样式 */
.chat-history::-webkit-scrollbar {
  width: 6px;
}

.chat-history::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 10px;
}

.chat-history::-webkit-scrollbar-thumb {
  background: var(--primary-light);
  border-radius: 10px;
}

.chat-history::-webkit-scrollbar-thumb:hover {
  background: var(--primary-color);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .voice-chat-container {
    height: 100vh;
  }
  
  .chat-header {
    padding: 20px;
  }
  
  .chat-header h2 {
    font-size: 24px;
  }
  
  .chat-history {
    padding: 16px;
    gap: 16px;
  }
  
  .message {
    max-width: 90%;
    padding: 14px 18px;
  }
  
  .message-content p {
    font-size: 15px;
  }
  
  .chat-input {
    padding: 16px;
    gap: 12px;
  }
  
  .record-btn {
    padding: 16px 20px;
    font-size: 16px;
  }
  
  .text-input-area input {
    padding: 12px 16px;
    font-size: 15px;
  }
  
  .send-btn {
    padding: 12px 20px;
    font-size: 15px;
  }
  
  .chat-footer {
    padding: 10px 16px;
  }
  
  .clear-btn {
    padding: 6px 14px;
    font-size: 12px;
  }
}

/* 加载动画 */
.loading-indicator {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px;
  background-color: var(--card-background);
  border-radius: var(--border-radius);
  box-shadow: var(--shadow);
  align-self: flex-start;
}

.loading-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background-color: var(--primary-color);
  animation: loadingBounce 1.4s infinite ease-in-out both;
}

.loading-dot:nth-child(1) {
  animation-delay: -0.32s;
}

.loading-dot:nth-child(2) {
  animation-delay: -0.16s;
}

@keyframes loadingBounce {
  0%, 80%, 100% {
    transform: scale(0);
  }
  40% {
    transform: scale(1);
  }
}
</style>