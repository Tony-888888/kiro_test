<template>
  <div class="upload-page">
    <h2>视频上传</h2>
    
    <el-upload
      ref="uploadRef"
      class="upload-demo"
      drag
      :action="uploadUrl"
      :auto-upload="false"
      :on-change="handleFileChange"
      :on-success="handleUploadSuccess"
      :on-error="handleUploadError"
      :on-progress="handleUploadProgress"
      :limit="1"
      accept="video/*"
    >
      <el-icon class="el-icon--upload"><upload-filled /></el-icon>
      <div class="el-upload__text">
        拖拽视频文件到此处,或<em>点击上传</em>
      </div>
      <template #tip>
        <div class="el-upload__tip">
          支持 mp4, avi, mov, mkv, flv, wmv 格式,最大 2GB
        </div>
      </template>
    </el-upload>
    
    <div v-if="uploadProgress > 0" style="margin-top: 20px;">
      <el-progress :percentage="uploadProgress" />
    </div>
    
    <el-button
      type="primary"
      @click="submitUpload"
      :loading="uploading"
      :disabled="!selectedFile"
      style="margin-top: 20px;"
    >
      开始上传
    </el-button>
    
    <el-divider />
    
    <div v-if="uploadedVideo" class="upload-result">
      <h3>上传成功</h3>
      <el-descriptions :column="1" border>
        <el-descriptions-item label="视频ID">{{ uploadedVideo.video_id }}</el-descriptions-item>
        <el-descriptions-item label="文件名">{{ uploadedVideo.filename }}</el-descriptions-item>
        <el-descriptions-item label="状态">{{ uploadedVideo.status }}</el-descriptions-item>
      </el-descriptions>
      
      <el-button
        type="success"
        @click="createTask"
        style="margin-top: 20px;"
      >
        创建分析任务
      </el-button>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'
import api from '../services/api.js'

const uploadRef = ref()
const selectedFile = ref(null)
const uploading = ref(false)
const uploadProgress = ref(0)
const uploadedVideo = ref(null)

const uploadUrl = '/api/v1/videos/upload'

const handleFileChange = (file) => {
  selectedFile.value = file.raw
}

const submitUpload = async () => {
  if (!selectedFile.value) {
    ElMessage.warning('请先选择文件')
    return
  }
  
  uploading.value = true
  uploadProgress.value = 0
  
  try {
    const result = await api.uploadVideo(selectedFile.value, (progress) => {
      uploadProgress.value = progress
    })
    
    uploadedVideo.value = result
    ElMessage.success('视频上传成功!')
    
    // 清空选择
    uploadRef.value.clearFiles()
    selectedFile.value = null
    
  } catch (error) {
    ElMessage.error('上传失败: ' + (error.response?.data?.detail || error.message))
  } finally {
    uploading.value = false
  }
}

const handleUploadSuccess = (response) => {
  uploadedVideo.value = response
  ElMessage.success('上传成功!')
}

const handleUploadError = (error) => {
  ElMessage.error('上传失败: ' + error.message)
}

const handleUploadProgress = (event) => {
  uploadProgress.value = Math.round((event.percent * 100) / 100)
}

const createTask = async () => {
  if (!uploadedVideo.value) return
  
  try {
    const result = await api.createTask(uploadedVideo.value.video_id)
    ElMessage.success('任务创建成功!任务ID: ' + result.task_id)
    
    // 跳转到任务列表
    // 这里可以触发路由跳转或更新父组件状态
    
  } catch (error) {
    ElMessage.error('创建任务失败: ' + (error.response?.data?.detail || error.message))
  }
}
</script>

<style scoped>
.upload-page {
  max-width: 800px;
  margin: 0 auto;
}

.upload-demo {
  width: 100%;
}

.el-upload-dragger {
  width: 100%;
}

.upload-result {
  margin-top: 20px;
  padding: 20px;
  background-color: #f5f7fa;
  border-radius: 4px;
}
</style>
