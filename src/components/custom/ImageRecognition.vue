<script setup lang="ts">
import { ref, computed, onUnmounted } from 'vue'

const props = defineProps<{
  question: any
}>()

const emit = defineEmits(['finish'])

const memoryImages = computed(() => props.question.meta_data.memory_images || [])
const recognitionImages = computed(() => props.question.meta_data.recognition_images || [])
const phase = ref<'intro' | 'memory' | 'gap' | 'recognition_intro' | 'recognition'>('intro')
const currentImageIndex = ref(0)
const answers = ref<Record<string, boolean>>({}) // true: seen, false: not seen
const timer = ref<any>(null)

// 图片路径处理：假设图片都在 public/exam_assets/无意义图形再认/
const getMemoryImgUrl = (img: string) => `/exam_assets/无意义图形再认/记忆阶段/${img}`
const getRecogImgUrl = (img: string) => `/exam_assets/无意义图形再认/再认阶段/${img}`

const startMemory = () => {
  phase.value = 'memory'
  currentImageIndex.value = 0
  startMemoryTimer()
}

const startMemoryTimer = () => {
  if (timer.value) clearTimeout(timer.value)
  const showTime = props.question.meta_data.show_time || 5
  timer.value = setTimeout(() => {
    if (currentImageIndex.value < memoryImages.value.length - 1) {
      currentImageIndex.value++
      startMemoryTimer()
    } else {
      phase.value = 'gap'
    }
  }, showTime * 1000)
}

const startRecognitionIntro = () => {
  phase.value = 'recognition_intro'
}

const startRecognition = () => {
  phase.value = 'recognition'
  currentImageIndex.value = 0
}

const submitRecognition = (seen: boolean) => {
  const currentImg = recognitionImages.value[currentImageIndex.value]
  answers.value[currentImg] = seen
  
  if (currentImageIndex.value < recognitionImages.value.length - 1) {
    currentImageIndex.value++
  } else {
    emit('finish', answers.value)
  }
}

onUnmounted(() => {
  if (timer.value) clearTimeout(timer.value)
})
</script>

<template>
  <div class="bg-white shadow sm:rounded-lg p-6 min-h-[500px] flex flex-col justify-center items-center">
    <h2 class="text-xl font-bold text-gray-900 mb-6 absolute top-6 left-6">{{ question.content }}</h2>

    <!-- 介绍 -->
    <div v-if="phase === 'intro'" class="text-center">
      <p class="text-lg mb-8">下面将呈现一些图形，每个图形停留几秒。请记住这些图形，稍后我们将进行记忆测验。</p>
      <button @click="startMemory" class="px-6 py-3 bg-indigo-600 text-white rounded-md hover:bg-indigo-700">开始记忆</button>
    </div>

    <!-- 记忆阶段 -->
    <div v-else-if="phase === 'memory'" class="text-center">
      <div class="mb-4 text-gray-500">记忆阶段: {{ currentImageIndex + 1 }} / {{ memoryImages.length }}</div>
      <img :src="getMemoryImgUrl(memoryImages[currentImageIndex])" class="max-w-md max-h-80 mx-auto border shadow-sm" alt="Memory Image" />
    </div>

    <!-- 间隔 -->
    <div v-else-if="phase === 'gap'" class="text-center">
      <p class="text-lg mb-8">记忆阶段结束。准备好进行再认测验了吗？</p>
      <button @click="startRecognitionIntro" class="px-6 py-3 bg-indigo-600 text-white rounded-md hover:bg-indigo-700">下一步</button>
    </div>

    <!-- 再认介绍 -->
    <div v-else-if="phase === 'recognition_intro'" class="text-center">
       <p class="text-lg mb-8">下面将呈现一些图形。如果你刚才见过，请点击“见过”；如果刚才没有见过，请点击“没见过”。</p>
       <button @click="startRecognition" class="px-6 py-3 bg-indigo-600 text-white rounded-md hover:bg-indigo-700">开始再认</button>
    </div>

    <!-- 再认阶段 -->
    <div v-else-if="phase === 'recognition'" class="text-center">
      <div class="mb-4 text-gray-500">再认阶段: {{ currentImageIndex + 1 }} / {{ recognitionImages.length }}</div>
      <img :src="getRecogImgUrl(recognitionImages[currentImageIndex])" class="max-w-md max-h-80 mx-auto border shadow-sm mb-8" alt="Recognition Image" />
      <div class="flex justify-center space-x-6">
        <button @click="submitRecognition(true)" class="px-8 py-3 bg-green-600 text-white rounded-md hover:bg-green-700 text-lg">见过 (√)</button>
        <button @click="submitRecognition(false)" class="px-8 py-3 bg-red-600 text-white rounded-md hover:bg-red-700 text-lg">没见过 (×)</button>
      </div>
    </div>
  </div>
</template>
