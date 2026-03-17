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
      <span class="label-text text-sm font-semibold">简介</span>
      <span class="label-text-alt text-xs text-base-content/60">公开展示</span>
    </label>
    <textarea
      v-model="myProfile"
      rows="6"
      class="textarea textarea-bordered w-full bg-base-100/90"
      placeholder="介绍下你自己，让大家更了解你"
      maxlength="500"
    ></textarea>
  </fieldset>
</template>

<style scoped>

</style>
