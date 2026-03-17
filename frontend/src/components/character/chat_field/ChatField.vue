<script setup>
import { computed, nextTick, ref, useTemplateRef, watch } from 'vue'

import InputField from '@/components/character/chat_field/input_field/InputField.vue'
import CharacterPhotoField from '@/components/character/chat_field/character_photo_field/CharacterPhotoField.vue'
import ChatHistory from '@/components/character/chat_field/chat_history/ChatHistory.vue'

const props = defineProps(['friend'])

const modalRef = useTemplateRef('modal-ref')
const inputRef = useTemplateRef('input-ref')
const chatHistoryRef = useTemplateRef('chat-history-ref')
const history = ref([])

watch(
  () => props.friend?.id,
  () => {
    history.value = []
  },
)

async function showModal() {
  modalRef.value.showModal()

  await nextTick()
  inputRef.value.focus()
}

const modalStyle = computed(() => {
  if (!props.friend) return {}

  return {
    backgroundImage: `url(${props.friend.character.background_image})`,
  }
})

function handlePushBackMessage(msg) {
  history.value.push(msg)
  chatHistoryRef.value?.scrollToBottom()
}

function handleAppendMessageContent(payload) {
  const target = history.value.find(item => item.id === payload.id)
  if (!target) return

  target.content += payload.delta
  chatHistoryRef.value?.scrollToBottom()
}

function handleUpdateMessage(payload) {
  const target = history.value.find(item => item.id === payload.id)
  if (!target) return

  Object.assign(target, payload.patch)
}

function handlePushFrontMessage(msg) {
  history.value.unshift(msg)
}

function handleRetryMessage(payload) {
  inputRef.value?.retrySend(payload.retryPayload, payload.id)
}

function handleClose() {
  modalRef.value.close()
  inputRef.value.close()
}

defineExpose({
  showModal,
})
</script>

<template>
  <dialog ref="modal-ref" class="modal">
    <div class="modal-box h-[90vh] w-[95vw] max-w-5xl overflow-hidden rounded-[28px] border border-white/35 bg-white/12 p-0 shadow-[0_24px_80px_rgba(2,8,23,0.35)] backdrop-blur-md">
      <div class="absolute inset-0 bg-cover bg-center bg-no-repeat" :style="modalStyle"></div>
      <div class="absolute inset-0 bg-gradient-to-b from-slate-900/30 via-slate-900/52 to-slate-950/80"></div>
      <div class="relative z-10 flex h-full flex-col">
        <button
          @click="handleClose"
          class="btn btn-circle btn-sm absolute right-3 top-3 z-30 border-white/35 bg-slate-900/35 text-white hover:bg-slate-900/55"
        >
          ✕
        </button>
        <CharacterPhotoField v-if="friend" :character="friend.character" />
        <ChatHistory
          ref="chat-history-ref"
          v-if="friend"
          :history="history"
          :friendId="friend.id"
          :character="friend.character"
          @pushFrontMessage="handlePushFrontMessage"
          @retryMessage="handleRetryMessage"
        />
        <InputField
          v-if="friend"
          ref="input-ref"
          :friendId="friend.id"
          @pushBackMessage="handlePushBackMessage"
          @appendMessageContent="handleAppendMessageContent"
          @updateMessage="handleUpdateMessage"
        />
      </div>
    </div>
    <form method="dialog" class="modal-backdrop">
      <button @click="handleClose">close</button>
    </form>
  </dialog>
</template>

<style scoped>

</style>
