<script setup>
import Photo from "@/views/user/profile/components/Photo.vue";
import Username from "@/views/user/profile/components/Username.vue";
import Profile from "@/views/user/profile/components/Profile.vue";
import {useUserStore} from "@/stores/user.js";
import {ref, useTemplateRef} from "vue";
import api from "@/js/http/api.js";

const user = useUserStore()

const photoRef = useTemplateRef('photo-ref')
const usernameRef = useTemplateRef('username-ref')
const profileRef = useTemplateRef('profile-ref')
const errorMessage = ref('')

async function handleUpdate() {
  const photo = photoRef.value.myPhoto
  const photoFile = photoRef.value.myPhotoFile
  const username = usernameRef.value.myUsername.trim()
  const profile = profileRef.value.myProfile.trim()

  errorMessage.value = ''
  if (!photo) {
    errorMessage.value = '头像不能为空'
  } else if (!username) {
    errorMessage.value = '用户名不能为空'
  } else if (!profile) {
    errorMessage.value = '简介不能为空'
  } else {
    const formData = new FormData()
    formData.append('username', username)
    formData.append('profile', profile)
    if (photoFile) {
      formData.append('photo', photoFile)
    }
    try {
      const res = await api.post('/api/user/profile/update/', formData)
      const data = res.data
      if (data.result === 'success') {
        user.setUserInfo(data)
      } else {
        errorMessage.value = data.result
      }
    } catch (err) {
      errorMessage.value = err?.response?.data?.result || '上传失败，请稍后重试'
    }
  }
}
</script>

<template>
  <div class="app-page flex justify-center py-4 md:py-6">
    <div class="app-panel w-full max-w-4xl p-5 md:p-8">
      <div class="rounded-2xl border border-base-300 bg-gradient-to-r from-sky-100/40 via-base-100 to-teal-100/30 p-5">
        <div class="app-chip">Profile</div>
        <h3 class="mt-3 text-2xl font-black tracking-tight">编辑资料</h3>
        <p class="mt-1 text-sm text-base-content/70">更新头像、用户名和简介。</p>
      </div>

      <div class="mt-6 grid gap-6 lg:grid-cols-[280px,1fr]">
        <section class="app-panel-soft p-4 md:p-5">
          <Photo ref="photo-ref" :photo="user.photo" />
        </section>
        <section class="app-panel-soft p-4 md:p-5">
          <div class="space-y-2">
            <Username ref="username-ref" :username="user.username" />
            <Profile ref="profile-ref" :profile="user.profile" />
          </div>
        </section>
      </div>

      <p v-if="errorMessage" class="mt-4 rounded-xl border border-error/30 bg-error/10 px-3 py-2 text-sm text-error">{{ errorMessage }}</p>

      <div class="mt-4 flex justify-end">
        <button @click="handleUpdate" class="btn btn-neutral btn-wide">保存更新</button>
      </div>
    </div>
  </div>
</template>

<style scoped>

</style>
