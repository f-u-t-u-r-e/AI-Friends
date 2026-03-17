<script setup>
import { nextTick, onBeforeUnmount, onMounted, ref, useTemplateRef, watch } from 'vue'

import Message from '@/components/character/chat_field/chat_history/message/Message.vue'
import api from '@/js/http/api.js'
import { toUserMessage } from '@/js/http/httpError.js'

const props = defineProps(['history', 'friendId', 'character'])
const emit = defineEmits(['pushFrontMessage', 'retryMessage'])

const scrollRef = useTemplateRef('scroll-ref')
const sentinelRef = useTemplateRef('sentinel-ref')

const isLoading = ref(false)
const hasMessages = ref(true)
const loadError = ref('')
const lastMessageId = ref(0)

function checkSentinelVisible() {
  if (!sentinelRef.value || !scrollRef.value) return false

  const sentinelRect = sentinelRef.value.getBoundingClientRect()
  const scrollRect = scrollRef.value.getBoundingClientRect()
  return sentinelRect.top < scrollRect.bottom && sentinelRect.bottom > scrollRect.top
}

function resetState() {
  isLoading.value = false
  hasMessages.value = true
  loadError.value = ''
  lastMessageId.value = 0
}

function buildKnownIds() {
  return new Set(props.history.map(item => item.id))
}

async function loadMore() {
  if (isLoading.value || !hasMessages.value) return

  const currentFriendId = props.friendId
  isLoading.value = true
  loadError.value = ''

  let newMessages = []
  try {
    const res = await api.get('/api/friend/message/get_history/', {
      params: {
        last_message_id: lastMessageId.value,
        friend_id: props.friendId,
      },
    })

    const data = res.data
    if (data.result === 'success') {
      newMessages = data.messages || []
    } else {
      throw new Error(data.message || data.result || '历史消息加载失败')
    }
  } catch (err) {
    if (currentFriendId !== props.friendId) {
      isLoading.value = false
      return
    }
    loadError.value = toUserMessage(err, '历史消息加载失败')
    isLoading.value = false
    return
  }

  if (currentFriendId !== props.friendId) {
    isLoading.value = false
    return
  }
  isLoading.value = false

  if (newMessages.length === 0) {
    hasMessages.value = false
    return
  }

  const oldHeight = scrollRef.value.scrollHeight
  const oldTop = scrollRef.value.scrollTop
  const knownIds = buildKnownIds()

  let minId = lastMessageId.value
  for (const m of newMessages) {
    const userId = `user-${m.id}`
    const aiId = `ai-${m.id}`

    if (!knownIds.has(aiId)) {
      emit('pushFrontMessage', {
        id: aiId,
        role: 'ai',
        content: m.output,
        status: 'done',
      })
      knownIds.add(aiId)
    }

    if (!knownIds.has(userId)) {
      emit('pushFrontMessage', {
        id: userId,
        role: 'user',
        content: m.user_message,
        status: 'done',
      })
      knownIds.add(userId)
    }

    if (minId === 0 || m.id < minId) {
      minId = m.id
    }
  }

  lastMessageId.value = minId

  await nextTick()

  const newHeight = scrollRef.value.scrollHeight
  scrollRef.value.scrollTop = oldTop + newHeight - oldHeight

  if (checkSentinelVisible()) {
    await loadMore()
  }
}

function handleRetry(message) {
  emit('retryMessage', {
    id: message.id,
    retryPayload: message.retryPayload,
  })
}

let observer = null
onMounted(async () => {
  await loadMore()

  if (!scrollRef.value || !sentinelRef.value) return

  observer = new IntersectionObserver(
    entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          loadMore()
        }
      })
    },
    { root: scrollRef.value, rootMargin: '6px', threshold: 0 },
  )

  observer.observe(sentinelRef.value)
})

watch(
  () => props.friendId,
  async () => {
    resetState()
    await loadMore()
    await scrollToBottom()
  },
)

onBeforeUnmount(() => {
  observer?.disconnect()
})

async function scrollToBottom() {
  await nextTick()
  if (!scrollRef.value) return

  scrollRef.value.scrollTop = scrollRef.value.scrollHeight
}

defineExpose({
  scrollToBottom,
})
</script>

<template>
  <div
    ref="scroll-ref"
    class="relative flex-1 overflow-y-auto px-3 pb-4 pt-18 md:px-6 md:pb-6 md:pt-20 no-scrollbar"
  >
    <div ref="sentinel-ref" class="h-2"></div>
    <div v-if="loadError" class="mx-auto mb-2 w-fit rounded-xl border border-rose-200/40 bg-rose-600/20 px-3 py-1 text-xs text-rose-100">
      {{ loadError }}
    </div>
    <div
      v-else-if="!isLoading && history.length === 0 && !hasMessages"
      class="mx-auto mt-8 w-fit rounded-2xl border border-white/35 bg-slate-900/35 px-4 py-2 text-sm text-white/75"
    >
      还没有聊天记录，试试发第一条消息
    </div>
    <div class="space-y-2 md:space-y-3">
      <Message
        v-for="message in history"
        :key="message.id"
        :message="message"
        :character="character"
        @retry="handleRetry"
      />
    </div>
    <div
      v-if="isLoading"
      class="mx-auto mt-3 w-fit rounded-full border border-white/25 bg-slate-900/30 px-3 py-1 text-[11px] tracking-wide text-white/70"
    >
      加载中...
    </div>
  </div>
</template>

<style scoped>
.no-scrollbar::-webkit-scrollbar {
  display: none;
}

.no-scrollbar {
  -ms-overflow-style: none;
  scrollbar-width: none;
}
</style>
