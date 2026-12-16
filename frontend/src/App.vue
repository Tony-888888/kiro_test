<template>
  <div id="app">
    <el-container>
      <el-header>
        <h1>VD_CJ - 视频拆解应用</h1>
      </el-header>
      
      <el-container>
        <el-aside width="200px">
          <el-menu
            :default-active="activeIndex"
            @select="handleMenuSelect"
          >
            <el-menu-item index="upload">
              <el-icon><upload /></el-icon>
              <span>视频上传</span>
            </el-menu-item>
            <el-menu-item index="videos">
              <el-icon><video-camera /></el-icon>
              <span>视频列表</span>
            </el-menu-item>
            <el-menu-item index="tasks">
              <el-icon><list /></el-icon>
              <span>任务列表</span>
            </el-menu-item>
          </el-menu>
        </el-aside>
        
        <el-main>
          <UploadPage v-if="activeIndex === 'upload'" />
          <VideoListPage v-else-if="activeIndex === 'videos'" />
          <TaskListPage v-else-if="activeIndex === 'tasks'" />
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { Upload, VideoCamera, List } from '@element-plus/icons-vue'
import UploadPage from './pages/UploadPage.vue'
import VideoListPage from './pages/VideoListPage.vue'
import TaskListPage from './pages/TaskListPage.vue'

const activeIndex = ref('upload')

const handleMenuSelect = (index) => {
  activeIndex.value = index
}
</script>

<style>
#app {
  font-family: Avenir, Helvetica, Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  color: #2c3e50;
}

.el-header {
  background-color: #409EFF;
  color: white;
  display: flex;
  align-items: center;
}

.el-header h1 {
  margin: 0;
  font-size: 24px;
}

.el-aside {
  background-color: #f5f7fa;
  height: calc(100vh - 60px);
}

.el-main {
  padding: 20px;
  background-color: #ffffff;
}
</style>
