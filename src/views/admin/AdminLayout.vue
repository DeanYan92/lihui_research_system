<script setup lang="ts">
import { ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'

const router = useRouter()
const route = useRoute()
const user = JSON.parse(localStorage.getItem('user') || '{}')

const logout = () => {
  localStorage.removeItem('user')
  router.push('/login')
}

const navItems = [
  { name: '仪表盘', path: '/admin/dashboard', icon: 'ChartBarIcon' },
  { name: '答卷记录', path: '/admin/records', icon: 'DocumentReportIcon' },
  { name: '考卷管理', path: '/admin/exams', icon: 'ClipboardListIcon' },
]

const isActive = (path: string) => route.path === path
</script>

<template>
  <div class="min-h-screen bg-gray-100 flex">
    <!-- Sidebar -->
    <div class="bg-indigo-800 w-64 flex-shrink-0 flex flex-col text-white">
      <div class="h-16 flex items-center justify-center border-b border-indigo-700">
        <h1 class="text-xl font-bold">考官管理系统</h1>
      </div>
      <div class="flex-1 overflow-y-auto py-4">
        <nav class="space-y-1 px-2">
          <router-link
            v-for="item in navItems"
            :key="item.path"
            :to="item.path"
            :class="[
              isActive(item.path) ? 'bg-indigo-900 text-white' : 'text-indigo-100 hover:bg-indigo-700',
              'group flex items-center px-2 py-2 text-sm font-medium rounded-md'
            ]"
          >
            <!-- Icon placeholder -->
            <span class="mr-3 h-6 w-6 text-center text-lg">•</span>
            {{ item.name }}
          </router-link>
        </nav>
      </div>
      <div class="p-4 border-t border-indigo-700">
        <div class="flex items-center mb-4">
          <div class="h-8 w-8 rounded-full bg-indigo-500 flex items-center justify-center text-sm font-bold">
            {{ user.name?.[0] || 'A' }}
          </div>
          <div class="ml-3">
            <p class="text-sm font-medium text-white">{{ user.name }}</p>
            <p class="text-xs text-indigo-200">管理员</p>
          </div>
        </div>
        <button 
          @click="logout"
          class="w-full flex items-center justify-center px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-indigo-600 bg-white hover:bg-indigo-50"
        >
          退出登录
        </button>
      </div>
    </div>

    <!-- Main Content -->
    <div class="flex-1 overflow-auto">
      <main class="p-8">
        <router-view />
      </main>
    </div>
  </div>
</template>