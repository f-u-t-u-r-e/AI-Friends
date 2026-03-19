<script setup>
import {computed, ref, watch} from "vue";

const props = defineProps({
  apiBase: {
    type: String,
    default: '',
  },
  apiKeyMasked: {
    type: String,
    default: '',
  },
  hasApiKey: {
    type: Boolean,
    default: false,
  },
})
const myApiBase = ref(props.apiBase)
const myApiKey = ref('')
const clearApiKey = ref(false)

const keyHint = computed(() => {
  if (props.hasApiKey) {
    const masked = props.apiKeyMasked || '******'
    return `已配置：${masked}（留空保持不变）`
  }
  return '将用于该角色聊天'
})

const keyPlaceholder = computed(() => (
  props.hasApiKey ? '留空保持现有 API Key，输入则替换' : '输入你的 API Key'
))

watch(() => props.apiBase, newVal => {
  myApiBase.value = newVal
})

watch(
  () => [props.hasApiKey, props.apiKeyMasked],
  () => {
    myApiKey.value = ''
    clearApiKey.value = false
  },
)

defineExpose({
  myApiBase,
  myApiKey,
  clearApiKey,
})
</script>

<template>
  <fieldset class="fieldset w-full">
    <label class="label px-1">
      <span class="label-text text-sm font-semibold text-slate-700">API Base</span>
      <span class="label-text-alt text-xs text-slate-500">模型服务地址</span>
    </label>
    <input
      v-model="myApiBase"
      type="text"
      class="input h-11 w-full border-slate-300/70 bg-white/90 text-slate-800 placeholder:text-slate-400"
      placeholder="例如：https://api.openai.com/v1"
      maxlength="500"
    >
  </fieldset>
  <fieldset class="fieldset mt-1 w-full">
    <label class="label px-1">
      <span class="label-text text-sm font-semibold text-slate-700">API Key</span>
      <span class="label-text-alt text-xs text-slate-500">{{ keyHint }}</span>
    </label>
    <input
      v-model="myApiKey"
      type="password"
      class="input h-11 w-full border-slate-300/70 bg-white/90 text-slate-800 placeholder:text-slate-400"
      :placeholder="keyPlaceholder"
      maxlength="500"
      :disabled="clearApiKey"
    >
    <label v-if="hasApiKey" class="mt-2 flex cursor-pointer items-center gap-2 px-1 text-xs text-slate-600">
      <input v-model="clearApiKey" type="checkbox" class="checkbox checkbox-xs" />
      清空当前 API Key
    </label>
  </fieldset>
</template>

<style scoped>

</style>
