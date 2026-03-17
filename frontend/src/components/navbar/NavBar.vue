<script setup>
import MenuIcon from "@/components/navbar/icons/MenuIcon.vue";
import HomepageIcon from "@/components/navbar/icons/HomepageIcon.vue";
import FriendIcon from "@/components/navbar/icons/FriendIcon.vue";
import CreateIcon from "@/components/navbar/icons/CreateIcon.vue";
import SearchIcon from "@/components/navbar/icons/SearchIcon.vue";
import {useUserStore} from "@/stores/user.js";
import UserMenu from "@/components/navbar/UserMenu.vue";
import {ref, watch} from "vue";
import {useRoute, useRouter} from "vue-router";

const user = useUserStore()
const searchQuery = ref('')
const router = useRouter()
const route = useRoute()

watch(() => route.query.q, newQ => {
  searchQuery.value = newQ || ''
})

function handleSearch() {
  router.push({
    name: 'homepage-index',
    query: {
      q: searchQuery.value.trim(),
    }
  })
}
</script>

<template>
  <div class="drawer lg:drawer-open">
    <input id="my-drawer-4" type="checkbox" class="drawer-toggle" />
    <div class="drawer-content">
      <nav class="navbar sticky top-0 z-40 border-b border-slate-200/70 bg-white/75 shadow-sm backdrop-blur-xl">
        <div class="navbar-start gap-2 lg:w-auto lg:flex-none">
          <label for="my-drawer-4" aria-label="open sidebar" class="btn btn-square btn-ghost text-slate-700 lg:hidden">
            <MenuIcon />
          </label>
          <RouterLink :to="{name: 'homepage-index'}" class="group flex items-center gap-2 px-1">
            <div class="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-teal-600 to-blue-600 text-sm font-black text-white shadow-sm">AI</div>
            <div class="text-xl font-black tracking-tight text-slate-900">
              <span class="bg-gradient-to-r from-teal-700 to-blue-700 bg-clip-text text-transparent">AIFriends</span>
            </div>
          </RouterLink>
        </div>

        <div class="navbar-center hidden min-w-0 flex-1 items-center px-3 lg:flex">
          <form @submit.prevent="handleSearch" class="relative h-11 w-full">
            <input
              v-model="searchQuery"
              class="input h-11 w-full rounded-full border-slate-300/75 bg-white/95 pl-4 pr-28 text-slate-800"
              placeholder="搜索你感兴趣的角色、人设或主题"
            />
            <button class="btn btn-sm absolute right-1 top-1 h-9 min-h-9 rounded-full border-none bg-gradient-to-r from-teal-600 to-blue-600 px-4 text-white shadow">
              <SearchIcon />
              搜索
            </button>
          </form>
        </div>

        <div class="navbar-end items-center gap-1 md:gap-2 lg:w-auto lg:flex-none">
          <RouterLink
            v-if="user.isLogin()"
            :to="{name: 'create-index'}"
            active-class="!border-cyan-300/80 !bg-cyan-50 !text-slate-800"
            class="btn h-11 min-h-11 gap-1.5 rounded-full border border-slate-200/80 bg-white/86 px-1.5 text-sm font-semibold text-slate-700 hover:bg-white [&_svg]:size-5"
          >
            <CreateIcon />
            创作
          </RouterLink>
          <RouterLink v-if="user.hasPulledUserInfo && !user.isLogin()" :to="{name: 'user-account-login-index'}" class="btn rounded-full border-none bg-slate-900 text-sm font-semibold text-white shadow-sm hover:bg-slate-800">
            登录
          </RouterLink>
          <UserMenu v-else-if="user.isLogin()" />
        </div>
      </nav>

      <div class="px-4 pt-3 lg:hidden">
        <form @submit.prevent="handleSearch" class="relative">
          <input
            v-model="searchQuery"
            class="input h-10 w-full rounded-full border-slate-300/75 bg-white/95 pl-4 pr-24 text-slate-800"
            placeholder="搜索内容"
          />
          <button class="btn btn-xs absolute right-1 top-1 rounded-full border-none bg-teal-600 px-3 text-white">搜索</button>
        </form>
      </div>
      <slot></slot>
    </div>

    <div class="drawer-side">
      <label for="my-drawer-4" aria-label="close sidebar" class="drawer-overlay"></label>
      <aside class="flex min-h-full w-64 flex-col border-r border-slate-200/60 bg-white/85 p-3 backdrop-blur-xl">
        <div class="mb-3 rounded-2xl border border-slate-200/80 bg-white/90 p-4">
          <div class="text-xs font-semibold uppercase tracking-[0.2em] text-slate-500">Navigation</div>
          <div class="mt-1 text-lg font-black text-slate-900">AIFriends</div>
        </div>
        <ul class="menu w-full grow gap-1 rounded-2xl border border-slate-200/80 bg-white/85 p-2">
          <li>
            <RouterLink :to="{name: 'homepage-index'}" active-class="bg-gradient-to-r from-teal-600 to-blue-600 text-white shadow-sm" class="rounded-xl py-3 text-base font-semibold text-slate-800">
              <HomepageIcon />
              <span class="ml-2 whitespace-nowrap">首页</span>
            </RouterLink>
          </li>
          <li>
            <RouterLink :to="{name: 'friend-index'}" active-class="bg-gradient-to-r from-teal-600 to-blue-600 text-white shadow-sm" class="rounded-xl py-3 text-base font-semibold text-slate-800">
              <FriendIcon />
              <span class="ml-2 whitespace-nowrap">好友</span>
            </RouterLink>
          </li>
          <li>
            <RouterLink :to="{name: 'create-index'}" active-class="bg-gradient-to-r from-emerald-200/95 via-cyan-200/95 to-sky-200/95 text-slate-800 shadow-sm" class="rounded-xl py-3 text-base font-semibold text-slate-700 hover:bg-white/90">
              <CreateIcon />
              <span class="ml-2 whitespace-nowrap">创作</span>
            </RouterLink>
          </li>
        </ul>
      </aside>
    </div>
  </div>
</template>

<style scoped>
@media (min-width: 1024px) {
  .navbar-start,
  .navbar-center,
  .navbar-end {
    display: flex;
    align-items: center;
  }

  .navbar-start,
  .navbar-end {
    width: auto;
    flex: 0 0 auto;
  }

  .navbar-center {
    width: auto;
    min-width: 0;
    flex: 1 1 auto;
  }
}
</style>
