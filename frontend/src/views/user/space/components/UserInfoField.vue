<script setup>
import {getUserAvatar, onUserAvatarError} from "@/js/user/avatar.js";

defineProps(['userProfile'])
</script>

<template>
  <div v-if="userProfile" class="app-panel flex flex-col items-center gap-5 p-5 md:flex-row md:items-start md:gap-7 md:p-6">
    <div class="avatar shrink-0">
      <div class="w-32 rounded-full ring-4 ring-white/90 shadow-lg md:w-40">
        <img :src="getUserAvatar(userProfile.photo)" @error="onUserAvatarError" alt="">
      </div>
    </div>
    <div class="flex min-w-0 flex-1 flex-col justify-center">
      <div class="text-3xl font-black tracking-tight line-clamp-1 break-all">{{ userProfile.username }}</div>
      <div class="mt-2 inline-flex w-fit items-center rounded-full border border-slate-300/70 bg-white/85 px-3 py-1 text-xs font-medium text-slate-600">
        AIFriends号：{{ userProfile.user_id }}
      </div>
      <div class="mt-4 rounded-xl border border-slate-200/70 bg-white/80 p-3 text-sm leading-7 text-slate-700 line-clamp-4 break-all">
        {{ userProfile.profile }}
      </div>
    </div>
  </div>
</template>

<style scoped>

</style>
