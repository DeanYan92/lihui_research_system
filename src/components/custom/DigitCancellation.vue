<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from 'vue'

const props = defineProps<{
  question: any
}>()

const emit = defineEmits(['finish'])

const timeLeft = ref(props.question.meta_data.time_limit || 120)
const timer = ref<any>(null)
const started = ref(false)
const matrix = ref<number[][]>([])
const selectedCells = ref<Set<string>>(new Set())

// 生成矩阵
const generateMatrix = () => {
  const rows = props.question.meta_data.matrix_size?.[0] || 10
  const cols = props.question.meta_data.matrix_size?.[1] || 20
  const newMatrix = []
  for (let i = 0; i < rows; i++) {
    const row = []
    for (let j = 0; j < cols; j++) {
      row.push(Math.floor(Math.random() * 10))
    }
    newMatrix.push(row)
  }
  matrix.value = newMatrix
}

const startTest = () => {
  if (matrix.value.length === 0) generateMatrix()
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
    selectedCells: Array.from(selectedCells.value),
    matrix: matrix.value,
    timeLeft: timeLeft.value
  })
}

const toggleCell = (r: number, c: number) => {
  const key = `${r}-${c}`
  if (selectedCells.value.has(key)) {
    selectedCells.value.delete(key)
  } else {
    selectedCells.value.add(key)
  }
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
      <p class="mb-4 text-gray-600 text-lg">规则：请找出并点击所有位于3和7之间（3...7 或 7...3）的数字。</p>
      <button 
        @click="startTest"
        class="px-6 py-3 bg-indigo-600 text-white rounded-md hover:bg-indigo-700"
      >
        开始测验
      </button>
    </div>

    <div v-else>
      <div class="overflow-x-auto">
        <div class="inline-block min-w-full">
          <!-- 顶部提示 -->
          <div class="mb-4 text-center text-sm text-gray-500">
             请在下方矩阵中找出所有符合规则的数字并点击划消
          </div>
          
          <div class="flex flex-col space-y-2 items-center">
            <div v-for="(row, rIndex) in matrix" :key="rIndex" class="flex justify-center space-x-2">
              <div 
                v-for="(cell, cIndex) in row" 
                :key="cIndex"
                class="w-8 h-8 sm:w-10 sm:h-10 border border-gray-200 flex items-center justify-center cursor-pointer select-none text-lg hover:bg-gray-100 transition-colors duration-150 rounded"
                :class="{'bg-indigo-50 border-indigo-300': selectedCells.has(`${rIndex}-${cIndex}`)}"
                @click="toggleCell(rIndex, cIndex)"
              >
                {{ cell }}
                <span v-if="selectedCells.has(`${rIndex}-${cIndex}`)" class="absolute text-red-500 opacity-70 text-2xl font-bold transform -rotate-12 select-none pointer-events-none">/</span>
              </div>
            </div>
          </div>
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
