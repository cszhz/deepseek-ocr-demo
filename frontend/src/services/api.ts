import axios from 'axios'

// Use relative path to work with nginx proxy in Docker deployment
// In development, this will use the dev server's proxy
// In production (Docker), this will use nginx proxy at port 8080
const API_BASE_URL = '/api/v1'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  }
})

export interface FileUploadResponse {
  success: boolean
  file_id?: string
  filename?: string
  file_size?: number
  file_url?: string
  message: string
}

export interface RecognizeResponse {
  success: boolean
  task_id?: string
  status: string
  message: string
}

export interface TaskStatusResponse {
  task_id: string
  status: string
  progress: number
  result?: {
    text: string
    markdown: string
    confidence: number
    char_count: number
    processing_time: number
  }
  error?: string
  created_at: string
  completed_at?: string
}

export interface UnderstandResponse {
  success: boolean
  task_id?: string
  message: string
}

export interface UnderstandStatusResponse {
  task_id: string
  status: string
  progress: number
  result?: {
    description: string
    confidence: number
    processing_time: number
  }
  error?: string
  created_at: string
  completed_at?: string
}

export interface DetectionResponse {
  success: boolean
  task_id?: string
  message: string
}

export interface DetectionStatusResponse {
  task_id: string
  status: string
  progress: number
  result?: {
    objects: string[]
    object_count: number
    bounding_boxes?: Array<{
      label: string
      x1: number
      y1: number
      x2: number
      y2: number
      confidence: number
    }>
    confidence: number
    processing_time: number
  }
  error?: string
  created_at: string
  completed_at?: string
}

export const uploadFile = async (file: File): Promise<FileUploadResponse> => {
  const formData = new FormData()
  formData.append('file', file)

  const response = await api.post('/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })

  return response.data
}

export const recognizeImage = async (
  fileId: string,
  options?: { language?: string; output_format?: string }
): Promise<RecognizeResponse> => {
  const response = await api.post('/recognize', {
    file_id: fileId,
    options
  })

  return response.data
}

export const getTaskStatus = async (taskId: string): Promise<TaskStatusResponse> => {
  const response = await api.get(`/recognize/${taskId}/status`)
  return response.data
}

export const understandImage = async (
  fileId: string,
  prompt?: string
): Promise<UnderstandResponse> => {
  const response = await api.post('/understand', {
    file_id: fileId,
    prompt: prompt || '<image>\nPlease describe what you see in this image, including: the scene, objects, people, actions, colors, and overall composition. Focus on the visual content rather than just reading any text.'
  })

  return response.data
}

export const getUnderstandingStatus = async (taskId: string): Promise<UnderstandStatusResponse> => {
  const response = await api.get(`/understand/${taskId}/status`)
  return response.data
}

export const detectObjects = async (
  fileId: string,
  prompt?: string
): Promise<DetectionResponse> => {
  const response = await api.post('/detect', {
    file_id: fileId,
    prompt: prompt || '<image>\nIdentify all objects in the image and output them in bounding boxes.'
  })

  return response.data
}

export const getDetectionStatus = async (taskId: string): Promise<DetectionStatusResponse> => {
  const response = await api.get(`/detect/${taskId}/status`)
  return response.data
}

export default api
