import { createRouter, createWebHistory } from 'vue-router'
import Login from '@/views/Login.vue'
import ExamList from '@/views/ExamList.vue'
import ExamTake from '@/views/ExamTake.vue'

// Admin Views
import AdminLayout from '@/views/admin/AdminLayout.vue'
import Dashboard from '@/views/admin/Dashboard.vue'
import RecordList from '@/views/admin/RecordList.vue'
import ExamManage from '@/views/admin/ExamManage.vue'

// 定义路由配置
const routes = [
  {
    path: '/',
    redirect: '/login',
  },
  {
    path: '/login',
    name: 'login',
    component: Login,
  },
  {
    path: '/exams',
    name: 'exams',
    component: ExamList,
  },
  {
    path: '/exam/:id',
    name: 'exam-take',
    component: ExamTake,
  },
  // Admin Routes
  {
    path: '/admin',
    component: AdminLayout,
    redirect: '/admin/dashboard',
    children: [
      { path: 'dashboard', name: 'admin-dashboard', component: Dashboard },
      { path: 'records', name: 'admin-records', component: RecordList },
      { path: 'exams', name: 'admin-exams', component: ExamManage },
    ]
  }
]

// 创建路由实例
const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
