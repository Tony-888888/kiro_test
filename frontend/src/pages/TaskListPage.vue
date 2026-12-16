<template>
  <div class="task-list-page">
    <h2>任务列表</h2>
    
    <el-table
      :data="tasks"
      v-loading="loading"
      style="width: 100%"
    >
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="video_id" label="视频ID" width="100" />
      <el-table-column prop="task_type" label="类型" width="120" />
      <el-table-column prop="status" label="状态" width="150">
        <template #default="scope">
          <el-tag :type="getStatusType(scope.row.status)">
            {{ scope.row.status }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="progress" label="进度" width="150">
        <template #default="scope">
          <el-progress
            :percentage="Math.round(scope.row.progress)"
            :status="getProgressStatus(scope.row.status)"
          />
        </template>
      </el-table-column>
      <el-table-column prop="error_message" label="错误信息" min-width="200">
        <template #default="scope">
          <span v-if="scope.row.error_message" style="color: #f56c6c;">
            {{ scope.row.error_message }}
          </span>
          <span v-else style="color: #909399;">-</span>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间" width="180">
        <template #default="scope">
          {{ formatDate(scope.row.created_at) }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="180" fixed="right">
        <template #default="scope">
          <el-button
            size="small"
            @click="viewTask(scope.row.id)"
          >
            查看
          </el-button>
          <el-button
            size="small"
            type="warning"
            @click="retryTask(scope.row.id)"
            :disabled="scope.row.status !== 'FAILED'"
          >
            重试
          </el-button>
        </template>
      </el-table-column>
    </el-table>
    
    <el-pagination
      v-model:current-page="currentPage"
      :page-size="pageSize"
      :total="total"
      layout="total, prev, pager, next"
      @current-change="loadTasks"
      style="margin-top: 20px; text-align: center;"
    />
    
    <!-- 任务详情对话框 -->
    <el-dialog
      v-model="taskDialogVisible"
      title="任务详情"
      width="70%"
    >
      <div v-if="selectedTask">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="任务ID">{{ selectedTask.id }}</el-descriptions-item>
          <el-descriptions-item label="视频ID">{{ selectedTask.video_id }}</el-descriptions-item>
          <el-descriptions-item label="任务类型">{{ selectedTask.task_type }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="getStatusType(selectedTask.status)">
              {{ selectedTask.status }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="进度">{{ selectedTask.progress.toFixed(1) }}%</el-descriptions-item>
          <el-descriptions-item label="重试次数">{{ selectedTask.retry_count }}</el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ formatDate(selectedTask.created_at) }}</el-descriptions-item>
          <el-descriptions-item label="完成时间">
            {{ selectedTask.finished_at ? formatDate(selectedTask.finished_at) : '-' }}
          </el-descriptions-item>
        </el-descriptions>
        
        <h3 style="margin-top: 20px;">子任务列表</h3>
        <el-table :data="selectedTask.subtasks" style="margin-top: 10px;">
          <el-table-column prop="module" label="模块" width="120" />
          <el-table-column prop="status" label="状态" width="120">
            <template #default="scope">
              <el-tag :type="getStatusType(scope.row.status)">
                {{ scope.row.status }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="progress" label="进度" width="120">
            <template #default="scope">
              {{ scope.row.progress.toFixed(1) }}%
            </template>
          </el-table-column>
          <el-table-column prop="error_message" label="错误信息" min-width="200">
            <template #default="scope">
              <span v-if="scope.row.error_message" style="color: #f56c6c;">
                {{ scope.row.error_message }}
              </span>
              <span v-else style="color: #909399;">-</span>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '../services/api.js'

const tasks = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
const taskDialogVisible = ref(false)
const selectedTask = ref(null)

const loadTasks = async () => {
  loading.value = true
  try {
    const skip = (currentPage.value - 1) * pageSize.value
    const result = await api.getTasks(null, null, skip, pageSize.value)
    tasks.value = result.tasks
    total.value = result.total
  } catch (error) {
    ElMessage.error('加载任务列表失败: ' + error.message)
  } finally {
    loading.value = false
  }
}

const viewTask = async (taskId) => {
  try {
    selectedTask.value = await api.getTask(taskId)
    taskDialogVisible.value = true
  } catch (error) {
    ElMessage.error('加载任务详情失败: ' + error.message)
  }
}

const retryTask = async (taskId) => {
  try {
    await api.retryTask(taskId)
    ElMessage.success('任务重试已启动')
    loadTasks()
  } catch (error) {
    ElMessage.error('重试失败: ' + (error.response?.data?.detail || error.message))
  }
}

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN')
}

const getStatusType = (status) => {
  const statusMap = {
    'CREATED': 'info',
    'QUEUED': 'info',
    'RUNNING': 'warning',
    'SUCCEEDED': 'success',
    'PARTIAL_SUCCEEDED': 'warning',
    'FAILED': 'danger',
    'CANCELED': 'info'
  }
  return statusMap[status] || 'info'
}

const getProgressStatus = (status) => {
  if (status === 'SUCCEEDED') return 'success'
  if (status === 'FAILED') return 'exception'
  return null
}

// 自动刷新任务列表
let refreshInterval = null

onMounted(() => {
  loadTasks()
  
  // 每5秒刷新一次任务列表
  refreshInterval = setInterval(() => {
    loadTasks()
  }, 5000)
})

// 清除定时器
import { onBeforeUnmount } from 'vue'
onBeforeUnmount(() => {
  if (refreshInterval) {
    clearInterval(refreshInterval)
  }
})
</script>

<style scoped>
.task-list-page {
  padding: 20px;
}
</style>
