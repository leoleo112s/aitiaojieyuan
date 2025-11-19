<template>
  <a-config-provider :locale="zhCN">
    <div id="app">
      <a-layout style="min-height: 100vh">
        <a-layout-header style="background: #fff; padding: 0 50px; box-shadow: 0 2px 8px rgba(0,0,0,0.1)">
          <div style="display: flex; align-items: center; height: 64px">
            <h1 style="margin: 0; font-size: 24px; font-weight: bold">
              政务文档模板处理系统
            </h1>
            <a-menu
              v-model:selectedKeys="selectedKeys"
              mode="horizontal"
              :style="{ marginLeft: '50px', flex: 1, border: 'none' }"
            >
              <a-menu-item key="templates" @click="$router.push('/templates')">
                模板管理
              </a-menu-item>
              <a-menu-item key="generate" @click="$router.push('/generate')">
                文档生成
              </a-menu-item>
            </a-menu>
          </div>
        </a-layout-header>
        <a-layout-content style="padding: 24px; background: #f0f2f5">
          <router-view />
        </a-layout-content>
      </a-layout>
    </div>
  </a-config-provider>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import zhCN from 'ant-design-vue/es/locale/zh_CN'

const route = useRoute()
const selectedKeys = ref(['templates'])

watch(() => route.path, (newPath) => {
  if (newPath.startsWith('/templates')) {
    selectedKeys.value = ['templates']
  } else if (newPath.startsWith('/generate')) {
    selectedKeys.value = ['generate']
  }
}, { immediate: true })
</script>

<style>
#app {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial,
    'Noto Sans', sans-serif, 'Apple Color Emoji', 'Segoe UI Emoji', 'Segoe UI Symbol',
    'Noto Color Emoji';
}

* {
  box-sizing: border-box;
}

body {
  margin: 0;
  padding: 0;
}
</style>
