<script setup>
import {ref, watch} from "vue";

const props = defineProps(['modelName'])
const myModelName = ref(props.modelName)

watch(() => props.modelName, newVal => {
  myModelName.value = newVal
})

defineExpose({
  myModelName,
})
</script>

<template>
  <fieldset class="fieldset w-full">
    <label class="label px-1">
      <span class="label-text text-sm font-semibold text-slate-700">模型名称</span>
      <span class="label-text-alt text-xs text-slate-500">必填</span>
    </label>
    <input
      v-model="myModelName"
      type="text"
      class="input h-11 w-full border-slate-300/70 bg-white/90 text-slate-800 placeholder:text-slate-400"
      placeholder="例如：deepseek-v3.2 / gpt-4.1-mini"
      maxlength="100"
    >
  </fieldset>
</template>

<style scoped>

</style>
