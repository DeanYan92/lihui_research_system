<script setup lang="ts">
import { ref, computed } from 'vue'
import axios from 'axios'

const props = defineProps<{
  exam: any
}>()

const emit = defineEmits(['finish'])
const answers = ref<Record<string, any>>({})
const submitting = ref(false)

// Group questions to render matrix tables
const questionGroups = computed(() => {
  const groups: any[] = []
  let currentGroup: any = null

  props.exam.questions.forEach((q: any) => {
    // Check if we should group this question with the previous one
    // Conditions: same type 'matrix', same options
    const isMatrix = q.q_type === 'matrix'
    const optionsStr = JSON.stringify(q.options)

    if (currentGroup && 
        currentGroup.type === 'matrix' && 
        isMatrix && 
        JSON.stringify(currentGroup.options) === optionsStr) {
      currentGroup.questions.push(q)
    } else if (currentGroup &&
        currentGroup.type === 'input' &&
        q.q_type === 'input') {
       // Group inputs as well for better layout control if needed, 
       // but here we just group them to render in the same block style
       currentGroup.questions.push(q)
    } else {
      // Start a new group
      if (currentGroup) {
        groups.push(currentGroup)
      }
      currentGroup = {
        type: q.q_type, // 'matrix' or 'single' or 'input'
        options: q.options,
        questions: [q]
      }
    }
  })

  if (currentGroup) {
    groups.push(currentGroup)
  }

  return groups
})

const submit = async () => {
  if (submitting.value) return
  
  // 简单校验
  if (Object.keys(answers.value).length < props.exam.questions.length) {
    if (!confirm('您还有未完成的题目，确定要提交吗？')) return
  }

  submitting.value = true
  try {
    const user = JSON.parse(localStorage.getItem('user') || '{}')
    await axios.post('/api/submit', {
      user_id: user.id,
      exam_id: props.exam.id,
      answers: answers.value,
      score: 0, // 后端或后续计算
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
  <div class="space-y-6">
    <div v-for="(group, gIndex) in questionGroups" :key="gIndex">
      
      <!-- Matrix Table View -->
      <div v-if="group.type === 'matrix'" class="bg-prof-surface shadow-sm sm:rounded-lg overflow-hidden border border-prof-border">
        <!-- 提示语 (针对食物频率量表) - 只在第一个表格显示 -->
        <div v-if="exam.title.includes('食物频率') && gIndex === 0" class="px-6 py-4 bg-gray-50 border-b border-prof-border text-prof-primary text-sm font-bold">
          请回忆过去的1个月，您的饮食中以下食物的摄取频率：
        </div>
        
        <!-- 提示语 (针对GSES量表) - 只在第一个表格显示 -->
        <div v-if="exam.title.includes('GSES') && gIndex === 0" class="px-6 py-4 bg-gray-50 border-b border-prof-border text-prof-primary text-sm font-bold">
          评价和判断的标准如下： 1 非常不同意 2 不同意 3 有点不同意 4 不太确定 5 有点同意 6 同意 7 非常同意
        </div>

        <div class="overflow-x-auto">
          <table class="min-w-full divide-y divide-prof-border">
            <thead class="bg-gray-50">
              <tr>
                <th scope="col" class="px-1 py-3 text-center text-xs font-bold text-prof-text-muted uppercase tracking-wider w-8 min-w-[30px] whitespace-nowrap">
                  序号
                </th>
                <th scope="col" class="px-4 py-3 text-left text-xs font-bold text-prof-text-muted uppercase tracking-wider w-1/3 min-w-[250px]">
                  题目
                </th>
                <th 
                  v-for="opt in group.options" 
                  :key="opt"
                  scope="col" 
                  class="px-2 py-3 text-center text-xs font-bold text-prof-text-muted uppercase tracking-wider min-w-[40px] whitespace-nowrap"
                >
                  {{ opt }}
                </th>
              </tr>
            </thead>
            <tbody class="bg-prof-surface divide-y divide-prof-border">
              <tr 
                v-for="(q, qIndex) in group.questions" 
                :key="q.id"
                :class="qIndex % 2 === 0 ? 'bg-prof-surface' : 'bg-gray-50'"
                class="hover:bg-gray-100 transition-colors"
              >
                <td class="px-2 py-4 text-sm font-bold text-prof-primary text-center">
                  {{ q.order }}
                </td>
                <td class="px-4 py-4 text-sm font-bold text-prof-text-main">
                  {{ q.content }}
                </td>
                <td 
                  v-for="opt in group.options" 
                  :key="opt"
                  class="px-2 py-4 text-center whitespace-nowrap cursor-pointer"
                  @click="answers[q.id] = opt"
                >
                  <div class="flex justify-center">
                    <input 
                      type="radio" 
                      :name="'q_' + q.id" 
                      :value="opt"
                      v-model="answers[q.id]"
                      class="focus:ring-prof-brand h-4 w-4 text-prof-brand border-gray-300 cursor-pointer"
                    >
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Input List View (For PANAS) -->
      <div v-else-if="group.type === 'input'" class="bg-prof-surface shadow-sm sm:rounded-lg overflow-hidden border border-prof-border">
         <!-- 提示语 (针对PANAS量表) - 只在第一个表格显示 -->
        <div v-if="exam.title.includes('PANAS') && gIndex === 0" class="px-6 py-4 bg-gray-50 border-b border-prof-border text-prof-primary text-sm font-bold">
          每道题得分都是从10到50，对于积极和消极情绪都是如此，较低的得分表示较低水平的积极/消极情绪，较高的得分表示较高水平的积极/消极情绪。
        </div>

        <div class="overflow-x-auto">
          <table class="min-w-full divide-y divide-prof-border">
            <thead class="bg-gray-50">
              <tr>
                <th scope="col" class="px-4 py-3 text-center text-xs font-bold text-prof-text-muted uppercase tracking-wider w-16 whitespace-nowrap">
                  序号
                </th>
                <th scope="col" class="px-4 py-3 text-left text-xs font-bold text-prof-text-muted uppercase tracking-wider w-1/3 min-w-[200px]">
                  题目
                </th>
                <th scope="col" class="px-4 py-3 text-left text-xs font-bold text-prof-text-muted uppercase tracking-wider min-w-[200px]">
                  评分 (10-50)
                </th>
              </tr>
            </thead>
            <tbody class="bg-prof-surface divide-y divide-prof-border">
              <tr 
                v-for="(q, qIndex) in group.questions" 
                :key="q.id"
                :class="qIndex % 2 === 0 ? 'bg-prof-surface' : 'bg-gray-50'"
                class="hover:bg-gray-100 transition-colors"
              >
                <td class="px-4 py-4 text-sm font-bold text-prof-primary text-center">
                  {{ q.order }}
                </td>
                <td class="px-4 py-4 text-sm font-bold text-prof-text-main">
                  {{ q.content }}
                </td>
                <td class="px-4 py-4">
                  <div class="flex items-center space-x-2">
                    <input 
                      type="number" 
                      min="10" 
                      max="50" 
                      v-model.number="answers[q.id]"
                      class="block w-32 px-3 py-2 border border-gray-300 rounded-md shadow-sm placeholder-gray-400 focus:outline-none focus:ring-prof-brand focus:border-prof-brand sm:text-sm"
                      placeholder="输入10-50"
                    >
                    <span v-if="answers[q.id] && (answers[q.id] < 10 || answers[q.id] > 50)" class="text-xs text-red-500">
                      请输入10-50之间的整数
                    </span>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Single Choice List View (Default) -->
      <div v-else class="space-y-6">
        <div 
          v-for="(q, index) in group.questions" 
          :key="q.id" 
          class="bg-prof-surface shadow-sm sm:rounded-lg p-8 border border-prof-border"
        >
          <div class="flex items-start">
            <span class="font-bold text-prof-primary mr-3 text-lg">{{ q.order || (index + 1) }}.</span>
            <div class="flex-1">
              <p class="text-lg font-medium text-prof-text-main mb-6 leading-relaxed">{{ q.content }}</p>
              
              <div class="space-y-3">
                <div 
                  v-for="opt in q.options" 
                  :key="opt"
                  class="flex items-center group cursor-pointer"
                  @click="answers[q.id] = opt"
                >
                  <div class="relative flex items-center justify-center">
                    <input 
                      type="radio" 
                      :name="'q_' + q.id" 
                      :id="'q_' + q.id + '_' + opt" 
                      :value="opt"
                      v-model="answers[q.id]"
                      class="peer appearance-none h-5 w-5 border border-gray-300 rounded-full checked:border-prof-brand checked:bg-prof-brand focus:ring-2 focus:ring-offset-1 focus:ring-prof-brand transition-all"
                    >
                    <div class="absolute w-2 h-2 rounded-full bg-white opacity-0 peer-checked:opacity-100 transition-opacity pointer-events-none"></div>
                  </div>
                  <label :for="'q_' + q.id + '_' + opt" class="ml-3 block text-base font-medium text-prof-text-main cursor-pointer group-hover:text-prof-brand transition-colors">
                    {{ opt }}
                  </label>
                </div>
              </div>

            </div>
          </div>
        </div>
      </div>

    </div>

    <div class="flex justify-center pt-8 pb-16">
      <button 
        @click="submit" 
        :disabled="submitting"
        class="inline-flex items-center px-8 py-3 border border-transparent text-lg font-medium rounded-md shadow-sm text-white bg-prof-brand hover:bg-prof-brand_hover focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-prof-brand disabled:bg-gray-400 disabled:cursor-not-allowed transition-all"
      >
        {{ submitting ? '提交中...' : '提交答卷' }}
      </button>
    </div>
  </div>
</template>
