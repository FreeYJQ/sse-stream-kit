<script setup>
import { ref } from 'vue'
import { useSSE } from '../../frontend/useSSE.js'

const messages = ref([])
const { connected, lastEventId, error, connect, close } = useSSE(
  'http://127.0.0.1:8000/events',
  {
    streamId: 'demo',
    onEvent: ({ id, event, data }) => {
      if (event === 'message') messages.value.push({ id, text: data.text })
    },
  },
)
</script>

<template>
  <div>
    <button @click="connect">连接</button>
    <button @click="close">断开</button>
    <p>状态：{{ connected ? '已连接' : '未连接' }} ｜ last_event_id: {{ lastEventId }}</p>
    <p v-if="error">错误：{{ error.message }}</p>
    <ul>
      <li v-for="m in messages" :key="m.id">[{{ m.id }}] {{ m.text }}</li>
    </ul>
  </div>
</template>
