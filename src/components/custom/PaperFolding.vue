<script setup lang="ts">
import { ref, computed } from 'vue'

const props = defineProps<{
  question: any
}>()

const emit = defineEmits(['finish'])

const questions = computed(() => props.question.meta_data.questions || [])
const answers = ref<Record<number, string>>({})
const submitting = ref(false)

// 图片路径处理
const getExampleImgUrl = (img: string) => `/exam_assets/折纸测验/例子/${img}`
const getQuestionImgUrl = (img: string) => `/exam_assets/折纸测验/题目/${img}`

const finishTest = () => {
  if (Object.keys(answers.value).length < questions.value.length) {
    if (!confirm('还有题目未完成，确定提交吗？')) return
  }
  emit('finish', answers.value)
}
</script>

<template>
  <div class="bg-white shadow sm:rounded-lg p-6">
    <h2 class="text-xl font-bold text-gray-900 mb-6">{{ question.content }}</h2>

    <!-- 例子 -->
    <div class="mb-8 p-4 bg-gray-50 rounded-lg">
      <h3 class="font-bold mb-4">示例：</h3>
      <div class="flex flex-col md:flex-row items-center space-y-4 md:space-y-0 md:space-x-8">
        <div class="text-center">
          <p class="mb-2 text-sm text-gray-500">题目</p>
          <img :src="getExampleImgUrl('例题.png')" class="max-h-40 border" alt="Example Question" />
        </div>
        <div class="text-center">
          <p class="mb-2 text-sm text-gray-500">解析</p>
          <img :src="getExampleImgUrl('例题解析.png')" class="max-h-40 border" alt="Example Answer" />
        </div>
      </div>
      <p class="mt-4 text-sm text-gray-600">
        请在心中进行折纸和扎孔操作，然后判断展开后的样子。
      </p>
    </div>

    <!-- 题目列表 -->
    <div class="space-y-8">
      <div v-for="(q, index) in questions" :key="q.id" class="border-t pt-6">
        <div class="flex items-start">
          <span class="font-bold text-lg mr-4">{{ index + 1 }}.</span>
          <div class="flex-1">
            <img :src="getQuestionImgUrl(q.image)" class="max-w-full mb-4 border" alt="Question Image" />
            <div class="flex space-x-6">
              <label v-for="opt in ['A', 'B', 'C', 'D', 'E']" :key="opt" class="flex items-center cursor-pointer">
                <input 
                  type="radio" 
                  :name="'q_' + q.id" 
                  :value="opt"
                  v-model="answers[q.id]"
                  class="focus:ring-indigo-500 h-5 w-5 text-indigo-600 border-gray-300"
                >
                <span class="ml-2 text-lg font-medium">{{ opt }}</span>
              </label>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="mt-8 text-center">
      <button 
        @click="finishTest"
        class="px-6 py-3 bg-green-600 text-white rounded-md hover:bg-green-700"
      >
        完成本项测验
      </button>
    </div>
  </div>
</template>
