<script setup>
import {ref} from "vue";
import {useUserStore} from "@/stores/user.js";
import {useRoute, useRouter} from "vue-router";
import api from "@/js/http/api.js";
import {toUserMessage} from "@/js/http/httpError.js";

const username = ref('')
const password = ref('')
const passwordConfirmed = ref('')
const errorMessage = ref('')

const user = useUserStore()
const router = useRouter()
const route = useRoute()

async function handleRegister() {
  errorMessage.value = ''
  if (!username.value.trim()) {
    errorMessage.value = '用户名不能为空'
  } else if (!password.value.trim()) {
    errorMessage.value = '密码不能为空'
  } else if (password.value.trim() !== passwordConfirmed.value.trim()) {
    errorMessage.value = '两次输入的密码不一致'
  } else {
    try {
      const res = await api.post('/api/user/account/register/', {
        username: username.value,
        password: password.value,
      })
      const data = res.data
      if (data.result === 'success') {
        user.setAccessToken(data.access)
        user.setUserInfo(data)
        const redirect = route.query.redirect
        if (typeof redirect === 'string' && redirect) {
          await router.push(redirect)
        } else {
          await router.push({
            name: 'homepage-index'
          })
        }
      } else {
        errorMessage.value = data.message || data.result
      }
    } catch (err) {
      errorMessage.value = toUserMessage(err, '注册失败，请稍后重试')
    }
  }
}
</script>

<template>
  <div class="app-page flex items-center justify-center py-10 md:py-14">
    <form @submit.prevent="handleRegister" class="app-panel w-full max-w-md p-6 md:p-7">
      <div class="app-chip">Account</div>
      <h1 class="mt-3 text-3xl font-black tracking-tight">创建账号</h1>
      <p class="mt-1 text-sm text-slate-600">注册后可创建角色并保存聊天历史。</p>

      <fieldset class="fieldset mt-5 w-full">
        <label class="label px-1">
          <span class="label-text text-sm font-semibold">用户名</span>
        </label>
        <input v-model="username" type="text" class="input input-bordered w-full bg-white/90" placeholder="请输入用户名" />
      </fieldset>

      <fieldset class="fieldset mt-1 w-full">
        <label class="label px-1">
          <span class="label-text text-sm font-semibold">密码</span>
        </label>
        <input v-model="password" type="password" class="input input-bordered w-full bg-white/90" placeholder="请输入密码" />
      </fieldset>

      <fieldset class="fieldset mt-1 w-full">
        <label class="label px-1">
          <span class="label-text text-sm font-semibold">确认密码</span>
        </label>
        <input v-model="passwordConfirmed" type="password" class="input input-bordered w-full bg-white/90" placeholder="再次输入密码" />
      </fieldset>

      <p v-if="errorMessage" class="mt-3 rounded-lg border border-error/30 bg-error/10 px-3 py-2 text-sm text-error">{{ errorMessage }}</p>

      <button class="btn btn-neutral mt-5 w-full">注册</button>
      <div class="mt-2 flex justify-end">
        <RouterLink :to="{name: 'user-account-login-index'}" class="btn btn-sm rounded-full border-none bg-transparent text-slate-600 hover:bg-slate-200/70">
          去登录
        </RouterLink>
      </div>
    </form>
  </div>
</template>

<style scoped>

</style>
