<script setup>
import {ref, watch} from "vue";

const props = defineProps(['name'])
const myName = ref(props.name)

watch(() => props.name, newVal => {
  myName.value = newVal
})

defineExpose({
  myName,
})
</script>

<template>
  <fieldset class="fieldset w-full">
    <label class="label px-1">
      <span class="label-text text-sm font-semibold text-slate-700">名字</span>
      <span class="label-text-alt text-xs text-slate-500">必填</span>
    </label>
    <input
      v-model="myName"
      type="text"
      class="input h-11 w-full border-slate-300/70 bg-white/90 text-slate-800 placeholder:text-slate-400"
      placeholder="给你的 AI 角色起一个名字"
      maxlength="50"
    >
  </fieldset>
</template>

<style scoped>

</style>
