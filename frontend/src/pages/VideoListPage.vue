<template>
  <div class="video-list-page">
    <h2>视频列表</h2>
    
    <el-table
      :data="videos"
      v-loading="loading"
      style="width: 100%"
    >
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="original_filename" label="文件名" min-width="200" />
      <el-table-column prop="file_size" label="大小" width="120">
        <template #default="scope">
          {{ formatFileSize(scope.row.file_size) }}
        </template>
      </el-table-column>
      <el-table-column prop="duration_ms" label="时长" width="120">
        <template #default="scope">
          {{ scope.row.duration_ms ? formatDuration(scope.row.duration_ms) : '-' }}
        </template>
      </el-table-column>
      <el-table-column prop="width" label="分辨率" width="120">
        <template #default="scope">
          {{ scope.row.width && scope.row.height ? `${scope.row.width}x${scope.row.height}` : '-' }}
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="150">
        <template #default="scope">
          <el-tag :type="getStatusType(scope.row.status)">
            {{ scope.row.status }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间" width="180">
        <template #default="scope">
          {{ formatDate(scope.row.created_at) }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="scope">
          <el-button
            size="small"
            type="primary"
            @click="createTask(scope.row.id)"
            :disabled="scope.row.status !== 'UPLOADED'"
          >
            创建任务
          </el-button>
          <el-button
            size="small"
            type="danger"
            @click="deleteVideo(scope.row.id)"
          >
            删除
          </el-button>
        </template>
      </el-table-column>
    </el-table>
    
    <el-pagination
      v-model:current-page="currentPage"
      :page-size="pageSize"
      :total="total"
      layout="total, prev, pager, next"
      @current-change="loadVideos"
      style="margin-top: 20px; text-align: center;"
    />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '../services/api.js'

const videos = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)

const loadVideos = async () => {
  loading.value = true
  try {
    const skip = (currentPage.value - 1) * pageSize.value
    const result = await api.getVideos(skip, pageSize.value)
    videos.value = result.videos
    total.value = result.total
  } catch (error) {
    ElMessage.error('加载视频列表失败: ' + error.message)
  } finally {
    loading.value = false
  }
}

const createTask = async (videoId) => {
  try {
    const result = await api.createTask(videoId)
    ElMessage.success('任务创建成功!任务ID: ' + result.task_id)
  } catch (error) {
    ElMessage.error('创建任务失败: ' + (error.response?.data?.detail || error.message))
  }
}

const deleteVideo = async (videoId) => {
  try {
    await ElMessageBox.confirm('确定要删除这个视频吗?', '警告', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await api.deleteVideo(videoId)
    ElMessage.success('视频已删除')
    loadVideos()
    
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败: ' + (error.response?.data?.detail || error.message))
    }
  }
}

const formatFileSize = (bytes) => {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i]
}

const formatDuration = (ms) => {
  const seconds = Math.floor(ms / 1000)
  const minutes = Math.floor(seconds / 60)
  const hours = Math.floor(minutes / 60)
  
  if (hours > 0) {
    return `${hours}:${String(minutes % 60).padStart(2, '0')}:${String(seconds % 60).padStart(2, '0')}`
  }
  return `${minutes}:${String(seconds % 60).padStart(2, '0')}`
}

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN')
}

const getStatusType = (status) => {
  const statusMap = {
    'CREATED': 'info',
    'UPLOADING': 'warning',
    'UPLOADED': 'success',
    'PRECHECK': 'warning',
    'TRANSCODING': 'warning',
    'QUEUED': 'info',
    'RUNNING': 'warning',
    'SUCCEEDED': 'success',
    'PARTIAL_SUCCEEDED': 'warning',
    'FAILED': 'danger',
    'CANCELED': 'info'
  }
  return statusMap[status] || 'info'
}

onMounted(() => {
  loadVideos()
})
</script>

<style scoped>
.video-list-page {
  padding: 20px;
}
</style>
