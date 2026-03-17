<script setup>
import Photo from "@/views/create/character/components/Photo.vue";
import Name from "@/views/create/character/components/Name.vue";
import Profile from "@/views/create/character/components/Profile.vue";
import Persona from "@/views/create/character/components/Persona.vue";
import ModelName from "@/views/create/character/components/ModelName.vue";
import ApiConfig from "@/views/create/character/components/ApiConfig.vue";
import BackgroundImage from "@/views/create/character/components/BackgroundImage.vue";
import {ref, useTemplateRef} from "vue";
import api from "@/js/http/api.js";
import {useRouter} from "vue-router";
import {useUserStore} from "@/stores/user.js";

const user = useUserStore()
const router = useRouter()

const photoRef = useTemplateRef('photo-ref')
const nameRef = useTemplateRef('name-ref')
const profileRef = useTemplateRef('profile-ref')
const personaRef = useTemplateRef('persona-ref')
const modelNameRef = useTemplateRef('model-name-ref')
const apiConfigRef = useTemplateRef('api-config-ref')
const backgroundImageRef = useTemplateRef('background-image-ref')
const errorMessage = ref('')

async function handleCreate() {
  const photo = photoRef.value.myPhoto
  const photoFile = photoRef.value.myPhotoFile
  const name = nameRef.value.myName?.trim()
  const profile = profileRef.value.myProfile?.trim()
  const persona = personaRef.value.myPersona?.trim()
  const modelName = modelNameRef.value.myModelName?.trim()
  const apiBase = apiConfigRef.value.myApiBase?.trim()
  const apiKey = apiConfigRef.value.myApiKey?.trim()
  const backgroundImage = backgroundImageRef.value.myBackgroundImage
  const backgroundImageFile = backgroundImageRef.value.myBackgroundImageFile

  errorMessage.value = ''
  if (!photo) {
    errorMessage.value = '头像不能为空'
  } else if (!name) {
    errorMessage.value = '名字不能为空'
  } else if (!profile) {
    errorMessage.value = '角色介绍不能为空'
  } else if (!persona) {
    errorMessage.value = '人设不能为空'
  } else if (!modelName) {
    errorMessage.value = '模型不能为空'
  } else if (!apiBase) {
    errorMessage.value = 'API地址不能为空'
  } else if (!apiKey) {
    errorMessage.value = 'API Key不能为空'
  } else if (!backgroundImage || !backgroundImageFile) {
    errorMessage.value = '聊天背景不能为空'
  } else if (!photoFile) {
    errorMessage.value = '头像不能为空'
  } else {
    const formData = new FormData()
    formData.append('name', name)
    formData.append('profile', profile)
    formData.append('persona', persona)
    formData.append('model_name', modelName)
    formData.append('api_base', apiBase)
    formData.append('api_key', apiKey)
    formData.append('photo', photoFile)
    formData.append('background_image', backgroundImageFile)

    try {
      const res = await api.post('/api/create/character/create/', formData)
      const data = res.data
      if (data.result === 'success') {
        await router.push({
          name: 'user-space-index',
          params: {
            user_id: user.id,
          }
        })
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
  <div class="app-page max-w-6xl py-8 md:py-12">
    <div class="overflow-hidden rounded-3xl border border-slate-200/85 bg-white/86 shadow-[0_20px_60px_rgba(2,8,23,0.12)] backdrop-blur-sm">
      <div class="gap-6 p-5 md:p-8">
        <div class="rounded-2xl border border-cyan-200/65 bg-gradient-to-r from-emerald-50 via-cyan-50 to-sky-100/60 p-5">
          <div class="app-chip border-cyan-200/70 bg-white/85 text-cyan-800">AI Friends Studio</div>
          <h3 class="mt-3 text-2xl font-black tracking-tight text-slate-800">创建角色</h3>
          <p class="mt-1 text-sm text-slate-600">完善人设、模型和 API 配置，发布你的专属 AI 伙伴。</p>
        </div>

        <div class="grid gap-6 lg:grid-cols-[320px,1fr]">
          <section class="rounded-2xl border border-slate-200/80 bg-white/72 p-4 md:p-5">
            <div class="space-y-4">
              <Photo ref="photo-ref" />
              <BackgroundImage ref="background-image-ref" />
              <div class="rounded-xl border border-slate-200/75 bg-white/78 p-3 text-xs leading-6 text-slate-600">
                图片支持本地上传；若裁剪不可用会自动回退到原图上传。
              </div>
            </div>
          </section>

          <section class="rounded-2xl border border-slate-200/80 bg-white/72 p-4 md:p-6">
            <div class="space-y-2">
              <Name ref="name-ref" />
              <Profile ref="profile-ref" />
              <Persona ref="persona-ref" />
              <ModelName ref="model-name-ref" />
              <ApiConfig ref="api-config-ref" />
            </div>
          </section>
        </div>

        <p v-if="errorMessage" class="rounded-xl border border-error/30 bg-error/10 px-3 py-2 text-sm text-error">{{ errorMessage }}</p>

        <div class="flex justify-end">
          <button
            @click="handleCreate"
            class="btn btn-wide border-cyan-300/80 bg-gradient-to-r from-emerald-200 via-cyan-200 to-sky-200 text-slate-800 shadow-sm hover:from-emerald-300 hover:via-cyan-300 hover:to-sky-300"
          >
            创建角色
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>

</style>
