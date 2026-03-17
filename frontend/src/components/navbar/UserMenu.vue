<script setup>
import { useUserStore } from '@/stores/user.js'
import UserSpaceIndex from '@/components/navbar/icons/UserSpaceIndex.vue'
import UserProfileIcon from '@/components/navbar/icons/UserProfileIcon.vue'
import UserLogoutIcon from '@/components/navbar/icons/UserLogoutIcon.vue'
import api from '@/js/http/api.js'
import { useRouter } from 'vue-router'
import { getUserAvatar, onUserAvatarError } from '@/js/user/avatar.js'

const user = useUserStore()
const router = useRouter()

function closeMenu() {
  const element = document.activeElement
  if (element && element instanceof HTMLElement) element.blur()
}

async function handleLogout() {
  try {
    const res = await api.post('/api/user/account/logout/')
    if (res.data.result === 'success') {
      user.logout()
      closeMenu()
      await router.push({
        name: 'homepage-index',
      })
    }
  } catch (err) {
  }
}
</script>

<template>
  <div class="dropdown dropdown-end flex items-center">
    <div
      tabindex="0"
      role="button"
      class="btn h-11 min-h-11 rounded-full border border-slate-200/80 bg-white/86 px-1.5 hover:bg-white"
    >
      <div class="avatar">
        <div class="w-7 rounded-full ring-2 ring-slate-200/70">
          <img :src="getUserAvatar(user.photo)" @error="onUserAvatarError" alt="">
        </div>
      </div>
      <span class="hidden max-w-28 line-clamp-1 break-all text-sm font-semibold text-slate-700 md:block">
        {{ user.username }}
      </span>
    </div>
    <ul tabindex="-1" class="dropdown-content menu z-50 mt-3 w-60 rounded-2xl border border-slate-200/85 bg-white/92 p-2 shadow-[0_18px_45px_rgba(2,8,23,0.16)] backdrop-blur-xl">
      <li class="mb-1">
        <RouterLink
          @click="closeMenu"
          :to="{name: 'user-space-index', params: {user_id: user.id}}"
          class="rounded-xl px-2 py-2"
        >
          <div class="avatar">
            <div class="w-10 rounded-full ring-2 ring-slate-200/80">
              <img :src="getUserAvatar(user.photo)" @error="onUserAvatarError" alt="">
            </div>
          </div>
          <div class="min-w-0">
            <div class="line-clamp-1 break-all text-base font-bold text-slate-800">{{ user.username }}</div>
            <div class="text-xs text-slate-500">ID: {{ user.id }}</div>
          </div>
        </RouterLink>
      </li>
      <li>
        <RouterLink @click="closeMenu" :to="{name: 'user-space-index', params: {user_id: user.id}}" class="rounded-xl py-3 text-sm font-semibold text-slate-700">
          <UserSpaceIndex />
          个人空间
        </RouterLink>
      </li>
      <li>
        <RouterLink @click="closeMenu" :to="{name: 'user-profile-index'}" class="rounded-xl py-3 text-sm font-semibold text-slate-700">
          <UserProfileIcon />
          编辑资料
        </RouterLink>
      </li>
      <li class="my-1 h-px bg-slate-200"></li>
      <li>
        <a @click="handleLogout" class="rounded-xl py-3 text-sm font-semibold text-rose-600 hover:bg-rose-50">
          <UserLogoutIcon />
          退出登录
        </a>
      </li>
    </ul>
  </div>
</template>

<style scoped>
</style>
