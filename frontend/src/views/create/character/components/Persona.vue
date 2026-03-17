<script setup>
import {ref, watch} from "vue";

const props = defineProps(['persona'])
const myPersona = ref(props.persona)

watch(() => props.persona, newVal => {
  myPersona.value = newVal
})

defineExpose({
  myPersona,
})
</script>

<template>
  <fieldset class="fieldset w-full">
    <label class="label px-1">
      <span class="label-text text-sm font-semibold text-slate-700">AI人设</span>
      <span class="label-text-alt text-xs text-slate-500">系统指令</span>
    </label>
    <textarea
      v-model="myPersona"
      rows="8"
      class="textarea w-full border-slate-300/70 bg-white/90 text-slate-800 placeholder:text-slate-400"
      placeholder="请描述角色说话风格、行为规则、禁忌与边界"
      maxlength="5000"
    ></textarea>
  </fieldset>
</template>

<style scoped>

</style>
