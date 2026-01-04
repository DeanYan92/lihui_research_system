<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'
import SimpleExam from '@/components/SimpleExam.vue'
import CustomExam from '@/components/CustomExam.vue'

const route = useRoute()
const router = useRouter()
const examId = route.params.id
const exam = ref<any>(null)
const loading = ref(true)

onMounted(async () => {
  try {
    const res = await axios.get(`/api/exams/${examId}`)
    exam.value = res.data
  } catch (e) {
    console.error(e)
    alert('加载考卷失败')
    router.push('/exams')
  } finally {
    loading.value = false
  }
})

const onFinish = () => {
  alert('考试结束，感谢参与！')
  router.push('/exams')
}
</script>

<template>
  <div v-if="loading" class="flex justify-center items-center min-h-screen">
    <div class="text-xl">加载中...</div>
  </div>
  <div v-else-if="exam" class="min-h-screen bg-gray-50 py-6">
    <div class="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="bg-white shadow sm:rounded-lg mb-6 p-6">
        <h1 class="text-2xl font-bold text-gray-900">{{ exam.title }}</h1>
        <p class="mt-2 text-gray-600">{{ exam.description }}</p>
      </div>

      <SimpleExam 
        v-if="exam.type === 'simple'" 
        :exam="exam" 
        @finish="onFinish"
      />
      <CustomExam 
        v-else-if="exam.type === 'custom'" 
        :exam="exam" 
        @finish="onFinish"
      />
    </div>
  </div>
</template>
