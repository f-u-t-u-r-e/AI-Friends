<script setup>
import {ref, watch} from "vue";

const props = defineProps(['profile'])
const myProfile = ref(props.profile)

watch(() => props.profile, newVal => {
  myProfile.value = newVal
})

defineExpose({
  myProfile,
})
</script>

<template>
  <fieldset class="fieldset w-full">
    <label class="label px-1">
      <span class="label-text text-sm font-semibold text-slate-700">角色介绍</span>
      <span class="label-text-alt text-xs text-slate-500">展示给用户</span>
    </label>
    <textarea
      v-model="myProfile"
      rows="4"
      class="textarea w-full border-slate-300/70 bg-white/90 text-slate-800 placeholder:text-slate-400"
      placeholder="简要描述角色定位、能力和适用场景"
      maxlength="100000"
    ></textarea>
  </fieldset>
</template>

<style scoped>

</style>
