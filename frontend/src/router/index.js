import { createRouter, createWebHistory } from 'vue-router'
import TemplateManagement from '../views/TemplateManagement.vue'
import DocumentGenerate from '../views/DocumentGenerate.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      redirect: '/templates'
    },
    {
      path: '/templates',
      name: 'templates',
      component: TemplateManagement,
      meta: { title: '模板管理' }
    },
    {
      path: '/generate',
      name: 'generate',
      component: DocumentGenerate,
      meta: { title: '文档生成' }
    }
  ]
})

router.beforeEach((to, from, next) => {
  document.title = to.meta.title ? `${to.meta.title} - 政务文档模板处理系统` : '政务文档模板处理系统'
  next()
})

export default router
