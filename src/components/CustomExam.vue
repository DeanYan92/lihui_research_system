<script setup lang="ts">
import { ref, computed } from 'vue'
import axios from 'axios'
import DigitSymbol from './custom/DigitSymbol.vue'
import DigitCancellation from './custom/DigitCancellation.vue'
import MemoryCalc from './custom/MemoryCalc.vue'
import ImageRecognition from './custom/ImageRecognition.vue'
import PaperFolding from './custom/PaperFolding.vue'

const props = defineProps<{
  exam: any
}>()

const emit = defineEmits(['finish'])
const currentStepIndex = ref(0)
const answers = ref<Record<string, any>>({})
const submitting = ref(false)

const currentQuestion = computed(() => {
  return props.exam.questions[currentStepIndex.value]
})

const isLastStep = computed(() => {
  return currentStepIndex.value === props.exam.questions.length - 1
})

const onStepFinish = (stepData: any) => {
  // 保存当前步骤的数据
  answers.value[currentQuestion.value.id] = stepData
  
  if (isLastStep.value) {
    submit()
  } else {
    currentStepIndex.value++
  }
}

const submit = async () => {
  submitting.value = true
  try {
    const user = JSON.parse(localStorage.getItem('user') || '{}')
    await axios.post('/api/submit', {
      user_id: user.id,
      exam_id: props.exam.id,
      answers: answers.value,
      score: 0,
      snapshot: {
        exam: props.exam,
        answers: answers.value
      }
    })
    emit('finish')
  } catch (e) {
    alert('提交失败: ' + e)
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <div>
    <div class="mb-4 bg-white p-4 shadow rounded-lg">
      <div class="text-sm font-medium text-gray-500 mb-1">进度</div>
      <div class="w-full bg-gray-200 rounded-full h-2.5">
        <div class="bg-indigo-600 h-2.5 rounded-full" :style="{ width: ((currentStepIndex + 1) / exam.questions.length * 100) + '%' }"></div>
      </div>
      <div class="text-right text-xs text-gray-500 mt-1">
        {{ currentStepIndex + 1 }} / {{ exam.questions.length }}
      </div>
    </div>

    <div v-if="currentQuestion">
      <component 
        :is="
          currentQuestion.q_type === 'custom_digit_symbol' ? DigitSymbol :
          currentQuestion.q_type === 'custom_digit_cancellation' ? DigitCancellation :
          currentQuestion.q_type === 'custom_memory_calc' ? MemoryCalc :
          currentQuestion.q_type === 'custom_image_recognition' ? ImageRecognition :
          currentQuestion.q_type === 'custom_paper_folding' ? PaperFolding : null
        "
        :question="currentQuestion"
        @finish="onStepFinish"
      />
    </div>
  </div>
</template>
