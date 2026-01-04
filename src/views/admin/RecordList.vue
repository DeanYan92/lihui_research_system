<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import axios from 'axios'

const records = ref<any[]>([])
const loading = ref(true)
const selectedRecord = ref<any>(null)
const showDetailModal = ref(false)

onMounted(async () => {
  await fetchRecords()
})

const fetchRecords = async () => {
  loading.value = true
  try {
    const res = await axios.get('/api/admin/records')
    records.value = res.data
  } catch (e) {
    console.error(e)
    alert('获取记录失败')
  } finally {
    loading.value = false
  }
}

const viewDetail = async (id: number) => {
  try {
    const res = await axios.get(`/api/admin/records/${id}`)
    selectedRecord.value = res.data
    showDetailModal.value = true
  } catch (e) {
    alert('获取详情失败')
  }
}

const closeDetail = () => {
  showDetailModal.value = false
  selectedRecord.value = null
}

const exportData = () => {
  // 简单的 CSV 导出
  const headers = ['ID', '考生姓名', '考生ID', '考卷', '提交时间', '分数']
  const csvContent = [
    headers.join(','),
    ...records.value.map(r => [
      r.id,
      r.student_name,
      r.student_id,
      r.exam_title,
      r.submit_time,
      r.score
    ].join(','))
  ].join('\n')

  const blob = new Blob(['\ufeff' + csvContent], { type: 'text/csv;charset=utf-8;' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.setAttribute('href', url)
  link.setAttribute('download', `exam_records_${new Date().toISOString().slice(0,10)}.csv`)
  link.click()
}
</script>

<template>
  <div>
    <div class="flex justify-between items-center mb-6">
      <h2 class="text-2xl font-bold text-gray-900">答卷记录</h2>
      <button 
        @click="exportData"
        class="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none"
      >
        导出 CSV
      </button>
    </div>

    <div class="bg-white shadow overflow-hidden border-b border-gray-200 sm:rounded-lg">
      <table class="min-w-full divide-y divide-gray-200">
        <thead class="bg-gray-50">
          <tr>
            <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">ID</th>
            <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">考生</th>
            <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">考卷</th>
            <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">提交时间</th>
            <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">分数</th>
            <th scope="col" class="relative px-6 py-3">
              <span class="sr-only">操作</span>
            </th>
          </tr>
        </thead>
        <tbody class="bg-white divide-y divide-gray-200">
          <tr v-if="loading">
            <td colspan="6" class="px-6 py-4 text-center text-sm text-gray-500">加载中...</td>
          </tr>
          <tr v-else-if="records.length === 0">
            <td colspan="6" class="px-6 py-4 text-center text-sm text-gray-500">暂无记录</td>
          </tr>
          <tr v-for="record in records" :key="record.id">
            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{{ record.id }}</td>
            <td class="px-6 py-4 whitespace-nowrap">
              <div class="text-sm font-medium text-gray-900">{{ record.student_name }}</div>
              <div class="text-sm text-gray-500">{{ record.student_id }}</div>
            </td>
            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">{{ record.exam_title }}</td>
            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{{ record.submit_time }}</td>
            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">{{ record.score }}</td>
            <td class="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
              <button @click="viewDetail(record.id)" class="text-indigo-600 hover:text-indigo-900">查看详情</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Detail Modal -->
    <div v-if="showDetailModal" class="fixed z-10 inset-0 overflow-y-auto" aria-labelledby="modal-title" role="dialog" aria-modal="true">
      <div class="flex items-end justify-center min-h-screen pt-4 px-4 pb-20 text-center sm:block sm:p-0">
        <div class="fixed inset-0 bg-gray-500 bg-opacity-75 transition-opacity" @click="closeDetail" aria-hidden="true"></div>
        <span class="hidden sm:inline-block sm:align-middle sm:h-screen" aria-hidden="true">&#8203;</span>
        <div class="inline-block align-bottom bg-white rounded-lg text-left overflow-hidden shadow-xl transform transition-all sm:my-8 sm:align-middle sm:max-w-3xl sm:w-full">
          <div class="bg-white px-4 pt-5 pb-4 sm:p-6 sm:pb-4">
            <div class="sm:flex sm:items-start">
              <div class="mt-3 text-center sm:mt-0 sm:ml-4 sm:text-left w-full">
                <h3 class="text-lg leading-6 font-medium text-gray-900" id="modal-title">
                  答卷详情
                </h3>
                <div class="mt-4 border-t border-gray-200 pt-4" v-if="selectedRecord">
                  <dl class="grid grid-cols-1 gap-x-4 gap-y-6 sm:grid-cols-2">
                    <div class="sm:col-span-1">
                      <dt class="text-sm font-medium text-gray-500">考生</dt>
                      <dd class="mt-1 text-sm text-gray-900">{{ selectedRecord.student_name }} ({{ selectedRecord.student_id }})</dd>
                    </div>
                    <div class="sm:col-span-1">
                      <dt class="text-sm font-medium text-gray-500">考卷</dt>
                      <dd class="mt-1 text-sm text-gray-900">{{ selectedRecord.exam_title }}</dd>
                    </div>
                    <div class="sm:col-span-2">
                      <dt class="text-sm font-medium text-gray-500">答案快照</dt>
                      <dd class="mt-1 text-sm text-gray-900 bg-gray-50 p-4 rounded overflow-auto max-h-96">
                        <pre class="whitespace-pre-wrap">{{ JSON.stringify(selectedRecord.snapshot?.answers, null, 2) }}</pre>
                      </dd>
                    </div>
                  </dl>
                </div>
              </div>
            </div>
          </div>
          <div class="bg-gray-50 px-4 py-3 sm:px-6 sm:flex sm:flex-row-reverse">
            <button type="button" @click="closeDetail" class="mt-3 w-full inline-flex justify-center rounded-md border border-gray-300 shadow-sm px-4 py-2 bg-white text-base font-medium text-gray-700 hover:bg-gray-50 focus:outline-none sm:mt-0 sm:ml-3 sm:w-auto sm:text-sm">
              关闭
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>