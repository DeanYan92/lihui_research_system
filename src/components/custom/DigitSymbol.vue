<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from 'vue'

const props = defineProps<{
  question: any
}>()

const emit = defineEmits(['finish'])

const timeLeft = ref(props.question.meta_data.time_limit || 90)
const timer = ref<any>(null)
const started = ref(false)
const answers = ref<Record<number, string>>({})
const testItems = computed(() => props.question.meta_data.test || [])
const mapping = computed(() => props.question.meta_data.mapping || [])

// 模拟符号输入，实际上可能是选择或键盘输入，这里简化为点击选择
const selectedSymbol = ref<string | null>(null)

const startTest = () => {
  started.value = true
  timer.value = setInterval(() => {
    timeLeft.value--
    if (timeLeft.value <= 0) {
      finishTest()
    }
  }, 1000)
}

const finishTest = () => {
  clearInterval(timer.value)
  emit('finish', {
    answers: answers.value,
    timeLeft: timeLeft.value
  })
}

const selectSymbol = (symbol: string) => {
  // selectedSymbol.value = symbol // 不再需要选中逻辑
}

const fillAnswer = (index: number) => {
  // if (selectedSymbol.value) {
  //   answers.value[index] = selectedSymbol.value
  // }
}

onUnmounted(() => {
  if (timer.value) clearInterval(timer.value)
})
</script>

<template>
  <div class="bg-white shadow sm:rounded-lg p-6">
    <div class="mb-4 flex justify-between items-center">
      <h2 class="text-xl font-bold text-gray-900">{{ question.content }}</h2>
      <div v-if="started" class="text-lg font-mono font-bold text-red-600">
        剩余时间: {{ timeLeft }}s
      </div>
    </div>

    <div v-if="!started" class="text-center py-10">
      <p class="mb-4 text-gray-600">请仔细阅读指导语，准备好后点击开始。</p>
      <div class="mb-6">
        <h3 class="font-bold mb-2">译码表示例：</h3>
        <div class="flex justify-center space-x-2">
          <div v-for="m in mapping" :key="m.digit" class="border p-2 text-center w-12">
            <div class="font-bold border-b mb-1">{{ m.digit }}</div>
            <div class="text-xl">{{ m.symbol }}</div>
          </div>
        </div>
      </div>
      <button 
        @click="startTest"
        class="px-6 py-3 bg-indigo-600 text-white rounded-md hover:bg-indigo-700"
      >开始测验</button>
    </div>

    <div v-else>
      <!-- 译码表 (置顶) -->
      <div class="mb-8 sticky top-0 bg-white p-4 border-b z-10 shadow-sm">
        <div class="flex justify-center space-x-1 sm:space-x-2 overflow-x-auto">
          <div v-for="m in mapping" :key="m.digit" class="border border-gray-300 p-1 sm:p-2 text-center w-12 sm:w-14 shrink-0" :class="{'ring-2 ring-indigo-500 bg-indigo-50': selectedSymbol === m.symbol}">
            <div class="font-bold border-b border-gray-300 mb-1 text-xl">{{ m.digit }}</div>
            <div class="text-2xl h-10 flex items-center justify-center">{{ m.symbol }}</div>
          </div>
        </div>
        <p class="text-center text-sm text-gray-500 mt-2">请参考上方译码表，在下方题目中选择正确的符号</p>
      </div>

      <!-- 答题区 -->
      <div class="grid grid-cols-5 sm:grid-cols-10 gap-y-6 gap-x-2 sm:gap-x-4">
        <div v-for="(digit, index) in testItems" :key="index" class="text-center">
          <div class="border border-gray-300 p-2 bg-gray-50 font-bold mb-1 text-xl">{{ digit }}</div>
          
          <select 
            v-model="answers[index]"
            class="block w-full border border-gray-300 p-1 h-10 sm:h-12 text-center text-xl focus:ring-indigo-500 focus:border-indigo-500 rounded-none appearance-none bg-white"
          >
            <option value="" disabled selected></option>
            <option v-for="m in mapping" :key="m.symbol" :value="m.symbol">{{ m.symbol }}</option>
          </select>
        </div>
      </div>

      <div class="mt-8 text-center">
        <button 
          @click="finishTest"
          class="px-6 py-2 bg-green-600 text-white rounded-md hover:bg-green-700"
        >
          完成并提交
        </button>
      </div>
    </div>
  </div>
</template>
