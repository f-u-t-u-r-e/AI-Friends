<script setup>
defineProps(['character'])
</script>

<template>
  <div class="pointer-events-none absolute left-3 top-3 z-20 max-w-[calc(100%-5.2rem)] md:left-6 md:top-5">
    <div class="inline-flex items-center gap-2 rounded-full border border-white/35 bg-slate-900/45 px-2 py-1.5 backdrop-blur-sm shadow-[0_8px_20px_rgba(2,8,23,0.25)]">
      <div class="avatar">
        <div class="w-8 rounded-full ring-2 ring-white/45">
          <img :src="character.photo" alt="">
        </div>
      </div>
      <div class="line-clamp-1 break-all text-sm font-semibold text-white">
        {{ character.name }}
      </div>
    </div>
  </div>
  <div class="pointer-events-none absolute left-3 right-3 top-16 z-20 md:left-6 md:right-6 md:top-18">
    <div class="app-chip border-white/35 bg-slate-900/35 text-white/85">
      AI Friend 对话中
    </div>
  </div>
</template>

<style scoped>
</style>
