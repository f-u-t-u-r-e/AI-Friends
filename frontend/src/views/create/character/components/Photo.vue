<script setup>
import {nextTick, onBeforeUnmount, ref, useTemplateRef, watch} from "vue";
import CameraIcon from "@/views/user/profile/components/icon/CameraIcon.vue";
import Croppie from 'croppie'
import 'croppie/croppie.css'

const props = defineProps(['photo'])
const myPhoto = ref(props.photo)
const myPhotoFile = ref(null)
let objectUrl = ''

watch(() => props.photo, newVal => {
  if (objectUrl) {
    URL.revokeObjectURL(objectUrl)
    objectUrl = ''
  }
  myPhoto.value = newVal
  myPhotoFile.value = null
})

const fileInputRef = useTemplateRef('file-input-ref')
const modalRef = useTemplateRef('modal-ref')
const croppieRef = useTemplateRef('croppie-ref')
let croppie = null
const isCroppieReady = ref(false)

function dataUrlToBlob(dataUrl) {
  const [meta, base64] = dataUrl.split(',')
  const mimeMatch = meta?.match(/data:(.*?);base64/)
  if (!mimeMatch || !base64) return null
  const binary = atob(base64)
  const bytes = new Uint8Array(binary.length)
  for (let i = 0; i < binary.length; i++) {
    bytes[i] = binary.charCodeAt(i)
  }
  return new Blob([bytes], {type: mimeMatch[1] || 'image/png'})
}

function setFilePreview(file) {
  if (objectUrl) {
    URL.revokeObjectURL(objectUrl)
  }
  objectUrl = URL.createObjectURL(file)
  myPhoto.value = objectUrl
  myPhotoFile.value = file
}

async function openModal(photo) {
  modalRef.value.showModal()
  await nextTick()
  isCroppieReady.value = false

  if (!croppie) {
    croppie = new Croppie(croppieRef.value, {
      viewport: {width: 200, height: 200, type: 'square'},
      boundary: {width: 300, height: 300},
      enableOrientation: true,
      enforceBoundary: true,
    })
  }

  try {
    await croppie.bind({
      url: photo,
    })
    isCroppieReady.value = true
    return true
  } catch (err) {
    modalRef.value.close()
    return false
  }
}

async function crop() {
  if (!croppie || !isCroppieReady.value) return

  let blob = await croppie.result({
    type: 'blob',
    format: 'png',
    size: 'viewport',
  })
  if (!blob || blob.size === 0) {
    const base64 = await croppie.result({
      type: 'base64',
      format: 'png',
      size: 'viewport',
    })
    blob = dataUrlToBlob(base64)
  }
  if (!blob || blob.size === 0) {
    window.alert('图片处理失败，请重试')
    return
  }

  const file = new File([blob], 'photo.png', {type: 'image/png'})
  setFilePreview(file)

  modalRef.value.close()
}

function onFileChange(e) {
  const file = e.target.files[0]
  e.target.value = ''
  if (!file) return
  if (file.type && !file.type.startsWith('image/')) {
    window.alert('请选择图片文件')
    return
  }

  const reader = new FileReader()
  reader.onload = async () => {
    const ok = await openModal(reader.result)
    if (!ok) {
      setFilePreview(file)
      window.alert('图片裁剪不可用，已改为原图上传')
    }
  }
  reader.onerror = () => {
    window.alert('图片读取失败，请重试')
  }
  reader.readAsDataURL(file)
}

onBeforeUnmount(() => {
  if (objectUrl) {
    URL.revokeObjectURL(objectUrl)
  }
  croppie?.destroy()
})

defineExpose({
  myPhoto,
  myPhotoFile,
})
</script>

<template>
  <fieldset class="fieldset w-full">
    <label class="label px-1">
      <span class="label-text text-sm font-semibold text-slate-700">角色头像</span>
      <span class="label-text-alt text-xs text-slate-500">建议 1:1</span>
    </label>
    <div class="flex justify-center rounded-2xl border border-dashed border-cyan-200/80 bg-white/72 p-5">
      <div class="avatar relative">
        <div v-if="myPhoto" class="w-32 rounded-full ring-2 ring-cyan-200/75">
          <img :src="myPhoto" alt="">
        </div>
        <div v-else class="flex h-32 w-32 items-center justify-center rounded-full bg-slate-100 text-xs text-slate-500">上传头像</div>
        <div @click="fileInputRef.click()" class="absolute left-0 top-0 flex h-32 w-32 cursor-pointer items-center justify-center rounded-full bg-black/25 transition hover:bg-black/35">
          <CameraIcon />
        </div>
      </div>
    </div>
  </fieldset>

  <input ref="file-input-ref" type="file" class="hidden" accept="image/*" @change="onFileChange">

  <dialog ref="modal-ref" class="modal">
    <div class="modal-box border border-slate-200/85 bg-white/96 text-slate-800 transition-none">
      <button @click="modalRef.close()" class="btn btn-sm btn-circle btn-ghost absolute right-2 top-2">✕</button>

      <div ref="croppie-ref" class="flex flex-col my-4"></div>

      <div class="modal-action">
        <button @click="modalRef.close()" class="btn border-slate-300/80 bg-white text-slate-700 hover:bg-slate-100">取消</button>
        <button @click="crop" class="btn border-cyan-300/80 bg-gradient-to-r from-emerald-200 via-cyan-200 to-sky-200 text-slate-800 hover:from-emerald-300 hover:via-cyan-300 hover:to-sky-300">确定</button>
      </div>
    </div>
  </dialog>
</template>

<style scoped>

</style>
