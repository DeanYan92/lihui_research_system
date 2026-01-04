<script setup lang="ts">
import { ref, onMounted } from 'vue'
import axios from 'axios'

const exams = ref<any[]>([])
const loading = ref(true)

onMounted(async () => {
  await fetchExams()
})

const fetchExams = async () => {
  loading.value = true
  try {
    const res = await axios.get('/api/admin/exams')
    exams.value = res.data
  } catch (e) {
    console.error(e)
    alert('获取考卷失败')
  } finally {
    loading.value = false
  }
}

const toggleStatus = async (exam: any) => {
  const newStatus = exam.status === 'published' ? 'draft' : 'published'
  try {
    await axios.post(`/api/admin/exams/${exam.id}/status`, { status: newStatus })
    exam.status = newStatus
  } catch (e) {
    alert('修改状态失败')
  }
}
</script>

<template>
  <div>
    <h2 class="text-2xl font-bold text-gray-900 mb-6">考卷管理</h2>

    <div class="bg-white shadow overflow-hidden border-b border-gray-200 sm:rounded-lg">
      <table class="min-w-full divide-y divide-gray-200">
        <thead class="bg-gray-50">
          <tr>
            <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">ID</th>
            <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">标题</th>
            <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">类型</th>
            <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">状态</th>
            <th scope="col" class="relative px-6 py-3">
              <span class="sr-only">操作</span>
            </th>
          </tr>
        </thead>
        <tbody class="bg-white divide-y divide-gray-200">
          <tr v-if="loading">
            <td colspan="5" class="px-6 py-4 text-center text-sm text-gray-500">加载中...</td>
          </tr>
          <tr v-for="exam in exams" :key="exam.id">
            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{{ exam.id }}</td>
            <td class="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">{{ exam.title }}</td>
            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
              <span :class="exam.type === 'simple' ? 'bg-green-100 text-green-800' : 'bg-blue-100 text-blue-800'" class="px-2 inline-flex text-xs leading-5 font-semibold rounded-full">
                {{ exam.type === 'simple' ? '标准问卷' : '认知测验' }}
              </span>
            </td>
            <td class="px-6 py-4 whitespace-nowrap">
              <span :class="exam.status === 'published' ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'" class="px-2 inline-flex text-xs leading-5 font-semibold rounded-full">
                {{ exam.status === 'published' ? '已发布' : '草稿' }}
              </span>
            </td>
            <td class="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
              <button 
                @click="toggleStatus(exam)"
                :class="exam.status === 'published' ? 'text-red-600 hover:text-red-900' : 'text-green-600 hover:text-green-900'"
              >
                {{ exam.status === 'published' ? '下架' : '发布' }}
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>