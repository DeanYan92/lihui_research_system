<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()
const exams = ref<any[]>([])
const user = ref<any>({})

onMounted(async () => {
  const userStr = localStorage.getItem('user')
  if (!userStr) {
    router.push('/login')
    return
  }
  user.value = JSON.parse(userStr)

  try {
    const res = await axios.get('/api/exams')
    exams.value = res.data
  } catch (e) {
    console.error(e)
  }
})

const startExam = (id: number) => {
  router.push(`/exam/${id}`)
}
</script>

<template>
  <div class="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
    <div class="px-4 py-6 sm:px-0">
      <h1 class="text-3xl font-bold text-gray-900 mb-6">欢迎, {{ user.name }}</h1>
      <div class="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <div v-for="exam in exams" :key="exam.id" class="bg-white overflow-hidden shadow rounded-lg divide-y divide-gray-200 flex flex-col">
          <div class="px-4 py-5 sm:p-6 flex-1 flex flex-col">
            <h3 class="text-lg font-medium text-gray-900">{{ exam.title }}</h3>
            <p class="mt-1 text-sm text-gray-500 flex-1">{{ exam.description }}</p>
            <div class="mt-4">
              <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium" :class="exam.type === 'simple' ? 'bg-green-100 text-green-800' : 'bg-blue-100 text-blue-800'">
                {{ exam.type === 'simple' ? '标准问卷' : '认知测验' }}
              </span>
            </div>
          </div>
          <div class="px-4 py-4 sm:px-6">
            <button @click="startExam(exam.id)" class="w-full inline-flex justify-center py-2 px-4 border border-transparent shadow-sm text-sm font-medium rounded-md text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500">
              开始考试
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>