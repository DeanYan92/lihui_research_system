<script setup lang="ts">
import { ref, onMounted } from 'vue'
import axios from 'axios'

const stats = ref({
  student_count: 0,
  exam_count: 0,
  record_count: 0
})

onMounted(async () => {
  try {
    const res = await axios.get('/api/admin/stats')
    stats.value = res.data
  } catch (e) {
    console.error(e)
  }
})
</script>

<template>
  <div>
    <h2 class="text-2xl font-bold text-gray-900 mb-6">仪表盘</h2>
    
    <div class="grid grid-cols-1 gap-5 sm:grid-cols-3">
      <!-- Card 1 -->
      <div class="bg-white overflow-hidden shadow rounded-lg">
        <div class="px-4 py-5 sm:p-6">
          <dt class="text-sm font-medium text-gray-500 truncate">
            注册考生
          </dt>
          <dd class="mt-1 text-3xl font-semibold text-gray-900">
            {{ stats.student_count }}
          </dd>
        </div>
      </div>

      <!-- Card 2 -->
      <div class="bg-white overflow-hidden shadow rounded-lg">
        <div class="px-4 py-5 sm:p-6">
          <dt class="text-sm font-medium text-gray-500 truncate">
            考卷总数
          </dt>
          <dd class="mt-1 text-3xl font-semibold text-gray-900">
            {{ stats.exam_count }}
          </dd>
        </div>
      </div>

      <!-- Card 3 -->
      <div class="bg-white overflow-hidden shadow rounded-lg">
        <div class="px-4 py-5 sm:p-6">
          <dt class="text-sm font-medium text-gray-500 truncate">
            答卷记录
          </dt>
          <dd class="mt-1 text-3xl font-semibold text-gray-900">
            {{ stats.record_count }}
          </dd>
        </div>
      </div>
    </div>

    <div class="mt-8 bg-white shadow rounded-lg p-6">
      <h3 class="text-lg font-medium text-gray-900 mb-4">系统公告</h3>
      <p class="text-gray-500">欢迎使用考官管理系统。请从左侧菜单选择功能。</p>
    </div>
  </div>
</template>