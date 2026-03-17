<script setup>
import {ref, watch} from "vue";

const props = defineProps(['apiBase', 'apiKey'])
const myApiBase = ref(props.apiBase)
const myApiKey = ref(props.apiKey)

watch(() => props.apiBase, newVal => {
  myApiBase.value = newVal
})

watch(() => props.apiKey, newVal => {
  myApiKey.value = newVal
})

defineExpose({
  myApiBase,
  myApiKey,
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
      <span class="label-text-alt text-xs text-slate-500">将用于该角色聊天</span>
    </label>
    <input
      v-model="myApiKey"
      type="password"
      class="input h-11 w-full border-slate-300/70 bg-white/90 text-slate-800 placeholder:text-slate-400"
      placeholder="输入你的 API Key"
      maxlength="500"
    >
  </fieldset>
</template>

<style scoped>

</style>
