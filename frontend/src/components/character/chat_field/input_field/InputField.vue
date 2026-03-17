<script setup>
import { onUnmounted, ref, useTemplateRef, watch } from 'vue'

import SendIcon from '@/components/character/icons/SendIcon.vue'
import streamApi from '@/js/http/streamApi.js'
import { useUserStore } from '@/stores/user.js'
import { ErrorCodes, toUserMessage } from '@/js/http/httpError.js'

const props = defineProps(['friendId'])
const emit = defineEmits(['pushBackMessage', 'appendMessageContent', 'updateMessage'])

const inputRef = useTemplateRef('input-ref')
const message = ref('')
const isSending = ref(false)

const user = useUserStore()

let processId = 0
let activeController = null

function abortActiveStream() {
  if (activeController) {
    activeController.abort()
    activeController = null
  }
}

function getDraftKey() {
  return `chat_draft_friend_${props.friendId}`
}

watch(
  () => props.friendId,
  () => {
    const draft = sessionStorage.getItem(getDraftKey())
    message.value = draft || ''
  },
  { immediate: true },
)

function focus() {
  inputRef.value?.focus()
}

async function runChatStream(content, aiMessageId, curId) {
  const controller = new AbortController()
  activeController = controller
  let hasFinished = false

  try {
    await streamApi('/api/friend/message/chat/', {
      body: {
        friend_id: props.friendId,
        message: content,
      },
      signal: controller.signal,
      maxAttempts: 2,
      timeoutMs: 35000,
      getAccessToken: () => user.accessToken,
      shouldRetry(err, ctx) {
        if (err.code === ErrorCodes.REQUEST_ABORTED) return false
        if (ctx.receivedPayload) return false
        return [
          ErrorCodes.NETWORK_TIMEOUT,
          ErrorCodes.NETWORK_ERROR,
          ErrorCodes.SERVER_ERROR,
        ].includes(err.code)
      },
      onmessage(data, isDone) {
        if (curId !== processId) return

        if (isDone) {
          hasFinished = true
          sessionStorage.removeItem(getDraftKey())
          emit('updateMessage', {
            id: aiMessageId,
            patch: {
              status: 'done',
            },
          })
          return
        }

        if (data.content) {
          emit('appendMessageContent', {
            id: aiMessageId,
            delta: data.content,
          })
        }
      },
      onerror(err, ctx) {
        if (curId !== processId) return
        if (err.code === ErrorCodes.REQUEST_ABORTED) return

        if (ctx.attempt < ctx.maxAttempts) {
          emit('updateMessage', {
            id: aiMessageId,
            patch: {
              status: 'retrying',
            },
          })
        }
      },
    })

    if (curId === processId && !hasFinished) {
      sessionStorage.removeItem(getDraftKey())
      emit('updateMessage', {
        id: aiMessageId,
        patch: {
          status: 'done',
        },
      })
    }
  } catch (err) {
    if (curId !== processId) return
    if (err.code === ErrorCodes.REQUEST_ABORTED) return

    message.value = content
    sessionStorage.setItem(getDraftKey(), content)

    emit('updateMessage', {
      id: aiMessageId,
      patch: {
        status: 'error',
        errorCode: err.code || ErrorCodes.UNKNOWN_ERROR,
        errorMessage: toUserMessage(err, '发送失败，请重试'),
        retryPayload: content,
      },
    })
  } finally {
    if (activeController === controller) {
      activeController = null
    }
    if (curId === processId) {
      isSending.value = false
    }
  }
}

async function sendMessage(content, { appendUser = true, reuseAiMessageId = null } = {}) {
  if (!content) return

  abortActiveStream()

  const curId = ++processId
  isSending.value = true
  const aiMessageId = reuseAiMessageId || crypto.randomUUID()

  if (appendUser) {
    emit('pushBackMessage', {
      id: crypto.randomUUID(),
      role: 'user',
      content,
      status: 'done',
    })

    emit('pushBackMessage', {
      id: aiMessageId,
      role: 'ai',
      content: '',
      status: 'streaming',
      retryPayload: content,
    })
  } else {
    emit('updateMessage', {
      id: aiMessageId,
      patch: {
        content: '',
        status: 'streaming',
        errorCode: null,
        errorMessage: '',
        retryPayload: content,
      },
    })
  }

  await runChatStream(content, aiMessageId, curId)
}

async function handleSend() {
  const content = message.value.trim()
  if (!content) return

  message.value = ''
  await sendMessage(content)
}

async function retrySend(retryPayload, aiMessageId) {
  const content = (retryPayload || '').trim()
  if (!content || !aiMessageId) return

  await sendMessage(content, {
    appendUser: false,
    reuseAiMessageId: aiMessageId,
  })
}

function close() {
  ++processId
  isSending.value = false
  abortActiveStream()
}

onUnmounted(() => {
  abortActiveStream()
})

defineExpose({
  focus,
  close,
  retrySend,
})
</script>

<template>
  <div class="z-20 border-t border-white/18 bg-slate-950/32 px-3 pb-3 pt-2 backdrop-blur-xl md:px-5 md:pb-5">
    <form @submit.prevent="handleSend" class="flex items-center gap-2 rounded-2xl border border-white/28 bg-white/8 p-2">
      <input
        ref="input-ref"
        v-model="message"
        :disabled="isSending"
        class="h-10 w-full rounded-xl border-none bg-transparent px-3 text-sm text-white placeholder:text-white/65 focus:outline-none"
        type="text"
        placeholder="输入消息..."
      >
      <button
        type="submit"
        class="btn btn-circle btn-sm border-teal-200/45 bg-teal-500/72 text-white hover:bg-teal-500"
        :class="isSending ? 'pointer-events-none opacity-40' : ''"
      >
        <SendIcon />
      </button>
    </form>
    <div v-if="isSending" class="mt-2 px-1 text-[11px] tracking-wide text-white/72">
      AI 正在回复...
    </div>
  </div>
</template>

<style scoped>

</style>
