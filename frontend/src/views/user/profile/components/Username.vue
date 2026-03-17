<script setup>
import {ref, watch} from "vue";

const props = defineProps(['username'])
const myUsername = ref(props.username)

watch(() => props.username, newVal => {
  myUsername.value = newVal
})

defineExpose({
  myUsername,
})
</script>

<template>
  <fieldset class="fieldset w-full">
    <label class="label px-1">
      <span class="label-text text-sm font-semibold">用户名</span>
      <span class="label-text-alt text-xs text-base-content/60">必填</span>
    </label>
    <input
      v-model="myUsername"
      type="text"
      class="input input-bordered w-full bg-base-100/90"
      placeholder="输入新的用户名"
      maxlength="150"
    >
  </fieldset>
</template>

<style scoped>

</style>
