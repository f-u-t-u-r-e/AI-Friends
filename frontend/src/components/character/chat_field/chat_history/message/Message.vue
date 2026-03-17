<script setup>
import { computed } from 'vue'

import { useUserStore } from '@/stores/user.js'
import { getUserAvatar, onUserAvatarError } from '@/js/user/avatar.js'

const props = defineProps(['message', 'character'])
const emit = defineEmits(['retry'])

const user = useUserStore()

const aiContent = computed(() => {
  if (props.message.content) return props.message.content
  if (props.message.status === 'streaming' || props.message.status === 'retrying') return '思考中...'
  return ''
})
</script>

<template>
  <div v-if="message.content || message.status === 'streaming' || message.status === 'retrying' || message.status === 'error'">
    <div v-if="message.role === 'ai'" class="flex items-start gap-2">
      <div class="avatar mt-0.5 shrink-0">
        <div class="w-9 rounded-full ring-2 ring-white/55">
          <img :src="character.photo" alt="">
        </div>
      </div>
      <div class="max-w-[84%] md:max-w-[78%]">
        <div class="rounded-2xl border border-white/45 bg-white/85 px-4 py-2.5 text-sm leading-6 text-slate-800 shadow-[0_10px_30px_rgba(15,23,42,0.12)]">
          {{ aiContent }}
        </div>
        <div v-if="message.status === 'error'" class="mt-1.5 ml-1 flex items-center gap-2 text-xs text-rose-100">
          <span>{{ message.errorMessage || '发送失败，请重试' }}</span>
          <button class="btn btn-xs border-rose-200/45 bg-rose-500/30 text-rose-50 hover:bg-rose-500/45" @click="emit('retry', message)">重试</button>
        </div>
        <div v-else-if="message.status === 'retrying'" class="mt-1.5 ml-1 text-xs text-amber-100">
          正在重试...
        </div>
      </div>
    </div>
    <div v-else class="flex justify-end gap-2">
      <div class="max-w-[84%] md:max-w-[78%]">
        <div class="rounded-2xl border border-teal-200/45 bg-gradient-to-br from-teal-500 to-sky-600 px-4 py-2.5 text-sm leading-6 text-white shadow-[0_10px_30px_rgba(13,148,136,0.32)]">
          {{ message.content }}
        </div>
      </div>
      <div class="avatar mt-0.5 shrink-0">
        <div class="w-9 rounded-full ring-2 ring-white/45">
          <img :src="getUserAvatar(user.photo)" @error="onUserAvatarError" alt="">
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>

</style>
