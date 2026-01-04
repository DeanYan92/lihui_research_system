<script setup lang="ts">
import { ref, computed, onUnmounted } from 'vue'

const props = defineProps<{
  question: any
}>()

const emit = defineEmits(['finish'])

const tasks = computed(() => props.question.meta_data.tasks || [])
const currentGroupIndex = ref(0)
const currentItemIndex = ref(0)
const phase = ref<'instruction' | 'calc' | 'recall'>('instruction') // instruction, calc, recall
const userAnswers = ref<Record<string, any>>({})
const currentCalcAnswer = ref('')
const currentRecallAnswers = ref<string[]>([])
const timer = ref<any>(null)

const currentGroup = computed(() => tasks.value[currentGroupIndex.value])
const currentItem = computed(() => currentGroup.value?.items[currentItemIndex.value])

const startGroup = () => {
  phase.value = 'calc'
  currentItemIndex.value = 0
  startItemTimer()
}

const startItemTimer = () => {
  if (timer.value) clearTimeout(timer.value)
  const showTime = props.question.meta_data.show_time || 5
  timer.value = setTimeout(() => {
    nextItem()
  }, showTime * 1000)
}

const nextItem = () => {
  // 保存当前算术题答案（如果有输入）
  if (!userAnswers.value[currentGroup.value.group_name]) {
    userAnswers.value[currentGroup.value.group_name] = { calc: [], recall: [] }
  }
  userAnswers.value[currentGroup.value.group_name].calc.push(currentCalcAnswer.value)
  currentCalcAnswer.value = ''

  if (currentItemIndex.value < currentGroup.value.items.length - 1) {
    currentItemIndex.value++
    startItemTimer()
  } else {
    // 进入回忆阶段
    phase.value = 'recall'
    currentRecallAnswers.value = new Array(currentGroup.value.items.length).fill('')
  }
}

const submitRecall = () => {
  userAnswers.value[currentGroup.value.group_name].recall = currentRecallAnswers.value
  
  if (currentGroupIndex.value < tasks.value.length - 1) {
    currentGroupIndex.value++
    phase.value = 'instruction'
  } else {
    emit('finish', userAnswers.value)
  }
}

onUnmounted(() => {
  if (timer.value) clearTimeout(timer.value)
})
</script>

<template>
  <div class="bg-white shadow sm:rounded-lg p-6 min-h-[400px] flex flex-col justify-center items-center">
    <h2 class="text-xl font-bold text-gray-900 mb-6 absolute top-6 left-6">{{ question.content }}</h2>

    <!-- 指导语阶段 -->
    <div v-if="phase === 'instruction'" class="text-center">
      <h3 class="text-2xl font-bold mb-4">第 {{ currentGroupIndex + 1 }} 组准备</h3>
      <p class="mb-8 text-gray-600">点击下方按钮开始本组测试。请尽快计算并记住后面的词语。</p>
      <button 
        @click="startGroup"
        class="px-6 py-3 bg-indigo-600 text-white rounded-md hover:bg-indigo-700"
      >
        开始
      </button>
    </div>

    <!-- 计算展示阶段 -->
    <div v-else-if="phase === 'calc'" class="text-center w-full max-w-md">
      <div class="text-4xl font-bold mb-8 flex justify-center items-center space-x-4">
        <span>{{ currentItem.calc }}</span>
        <span class="text-gray-400">?</span>
        <span class="text-blue-600">{{ currentItem.word }}</span>
      </div>
      <div class="mt-8">
        <input 
          v-model="currentCalcAnswer"
          type="number"
          placeholder="输入算式结果"
          class="text-center text-2xl p-2 border-b-2 border-indigo-500 focus:outline-none w-40"
          @keyup.enter="nextItem"
          autofocus
        />
        <p class="text-sm text-gray-400 mt-2">按按回车或等待跳转</p>
      </div>
    </div>

    <!-- 回忆阶段 -->
    <div v-else-if="phase === 'recall'" class="text-center w-full max-w-lg">
      <h3 class="text-xl font-bold mb-6">请按顺序回忆刚才出现的词语</h3>
      <div class="space-y-4">
        <div v-for="(item, index) in currentRecallAnswers" :key="index" class="flex items-center space-x-4">
          <span class="font-bold text-gray-500">{{ index + 1 }}.</span>
          <input 
            v-model="currentRecallAnswers[index]"
            type="text"
            class="flex-1 p-2 border border-gray-300 rounded-md focus:ring-indigo-500 focus:border-indigo-500"
            :placeholder="'词语 ' + (index + 1)"
          />
        </div>
      </div>
      <div class="mt-8">
        <button 
          @click="submitRecall"
          class="px-6 py-2 bg-green-600 text-white rounded-md hover:bg-green-700"
        >
          提交本组
        </button>
      </div>
    </div>
  </div>
</template>
