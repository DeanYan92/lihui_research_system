<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()
const role = ref('student')
const name = ref('')
const studentId = ref('')
const age = ref('')
const password = ref('')

const login = async () => {
  try {
    if (role.value === 'student') {
      const res = await axios.post('/api/login/student', {
        name: name.value,
        student_id: studentId.value,
        age: age.value
      })
      localStorage.setItem('user', JSON.stringify(res.data))
      router.push('/exams')
    } else {
      const res = await axios.post('/api/login/admin', {
        password: password.value
      })
      localStorage.setItem('user', JSON.stringify(res.data))
      router.push('/admin')
    }
  } catch (e) {
    alert('登录失败: ' + e)
  }
}
</script>

<template>
  <div class="min-h-screen flex items-center justify-center bg-gray-50 py-12 px-4 sm:px-6 lg:px-8">
    <div class="max-w-md w-full space-y-8">
      <div>
        <h2 class="mt-6 text-center text-3xl font-extrabold text-gray-900">
          考试系统登录
        </h2>
      </div>
      <div class="mt-8 space-y-6">
        <div class="flex justify-center space-x-4 mb-4">
          <button 
            @click="role = 'student'"
            :class="role === 'student' ? 'bg-indigo-600 text-white' : 'bg-gray-200 text-gray-700'"
            class="px-4 py-2 rounded-md"
          >
            我是考生
          </button>
          <button 
            @click="role = 'admin'"
            :class="role === 'admin' ? 'bg-indigo-600 text-white' : 'bg-gray-200 text-gray-700'"
            class="px-4 py-2 rounded-md"
          >
            我是考官
          </button>
        </div>

        <div v-if="role === 'student'" class="space-y-4">
          <input v-model="name" type="text" placeholder="姓名" class="appearance-none rounded-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 rounded-t-md focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 focus:z-10 sm:text-sm" />
          <input v-model="studentId" type="text" placeholder="ID" class="appearance-none rounded-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 focus:z-10 sm:text-sm" />
          <input v-model="age" type="number" placeholder="年龄" class="appearance-none rounded-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 rounded-b-md focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 focus:z-10 sm:text-sm" />
        </div>

        <div v-else class="space-y-4">
          <input v-model="password" type="password" placeholder="考官口令" class="appearance-none rounded-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 rounded-md focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 focus:z-10 sm:text-sm" />
        </div>

        <div>
          <button @click="login" class="group relative w-full flex justify-center py-2 px-4 border border-transparent text-sm font-medium rounded-md text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500">
            进入系统
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
