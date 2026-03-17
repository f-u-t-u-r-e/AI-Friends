<script setup>
import NavBar from "@/components/navbar/NavBar.vue";
import {onBeforeUnmount, onMounted, ref, watch} from "vue";
import {useUserStore} from "@/stores/user.js";
import api from "@/js/http/api.js";
import {useRoute, useRouter} from "vue-router";
import {toUserMessage} from "@/js/http/httpError.js";

const user = useUserStore()
const route = useRoute()
const router = useRouter()
const sessionExpiredMessage = ref('')

function handleAuthExpired() {
  sessionExpiredMessage.value = '登录状态已失效，请重新登录'
  if (route.name !== 'user-account-login-index') {
    router.replace({
      name: 'user-account-login-index',
      query: {
        redirect: route.fullPath,
      }
    })
  }
}

onMounted(async () => {
  window.addEventListener('auth:expired', handleAuthExpired)
  try {
    const res = await api.get('/api/user/account/get_user_info/')
    const data = res.data
    if (data.result === 'success') {
      user.setUserInfo(data)
    }
  } catch (err) {
    if (route.meta.needLogin) {
      sessionExpiredMessage.value = toUserMessage(err, '请先登录')
    }
  } finally {
    user.setHasPulledUserInfo(true)

    if (route.meta.needLogin && !user.isLogin()) {
      await router.replace({
        name: 'user-account-login-index',
        query: {
          redirect: route.fullPath,
        }
      })
    }
  }
})

onBeforeUnmount(() => {
  window.removeEventListener('auth:expired', handleAuthExpired)
})

watch(() => user.accessToken, (token) => {
  if (token) {
    sessionExpiredMessage.value = ''
  }
})
</script>

<template>
  <div class="relative min-h-screen">
    <div class="pointer-events-none absolute inset-0 opacity-50 [background-image:linear-gradient(rgba(15,23,42,0.04)_1px,transparent_1px),linear-gradient(90deg,rgba(15,23,42,0.04)_1px,transparent_1px)] [background-size:28px_28px]"></div>
    <NavBar>
      <div v-if="sessionExpiredMessage" class="mx-4 mt-4 rounded-xl border border-amber-300/60 bg-amber-100/80 px-4 py-3 text-sm font-medium text-amber-900 shadow-sm">
        {{ sessionExpiredMessage }}
      </div>
      <RouterView />
    </NavBar>
  </div>
</template>

<style scoped>

</style>
