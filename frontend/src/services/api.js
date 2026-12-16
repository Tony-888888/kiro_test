import axios from 'axios'

const apiClient = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器
apiClient.interceptors.request.use(
  config => {
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 响应拦截器
apiClient.interceptors.response.use(
  response => {
    return response.data
  },
  error => {
    console.error('API Error:', error)
    return Promise.reject(error)
  }
)

export default {
  // 视频相关API
  async uploadVideo(file, onProgress) {
    const formData = new FormData()
    formData.append('file', file)
    
    return apiClient.post('/videos/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      },
      onUploadProgress: (progressEvent) => {
        if (onProgress) {
          const percentCompleted = Math.round(
            (progressEvent.loaded * 100) / progressEvent.total
          )
          onProgress(percentCompleted)
        }
      }
    })
  },
  
  async getVideos(skip = 0, limit = 100) {
    return apiClient.get(`/videos/?skip=${skip}&limit=${limit}`)
  },
  
  async getVideo(videoId) {
    return apiClient.get(`/videos/${videoId}`)
  },
  
  async deleteVideo(videoId) {
    return apiClient.delete(`/videos/${videoId}`)
  },
  
  // 任务相关API
  async createTask(videoId, modules = ['asr', 'keyframes']) {
    return apiClient.post('/tasks/', {
      video_id: videoId,
      modules: modules
    })
  },
  
  async getTasks(videoId = null, status = null, skip = 0, limit = 100) {
    let url = `/tasks/?skip=${skip}&limit=${limit}`
    if (videoId) url += `&video_id=${videoId}`
    if (status) url += `&status=${status}`
    return apiClient.get(url)
  },
  
  async getTask(taskId) {
    return apiClient.get(`/tasks/${taskId}`)
  },
  
  async retryTask(taskId) {
    return apiClient.post(`/tasks/${taskId}/retry`)
  }
}
