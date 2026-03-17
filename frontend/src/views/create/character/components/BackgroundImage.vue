<script setup>
import {nextTick, onBeforeUnmount, ref, useTemplateRef, watch} from "vue";
import CameraIcon from "@/views/user/profile/components/icon/CameraIcon.vue";
import Croppie from "croppie";

const props = defineProps(['backgroundImage'])
const myBackgroundImage = ref(props.backgroundImage)
const myBackgroundImageFile = ref(null)
let objectUrl = ''

watch(() => props.backgroundImage, newVal => {
  if (objectUrl) {
    URL.revokeObjectURL(objectUrl)
    objectUrl = ''
  }
  myBackgroundImage.value = newVal
  myBackgroundImageFile.value = null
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
  myBackgroundImage.value = objectUrl
  myBackgroundImageFile.value = file
}

async function openModal(photo) {
  modalRef.value.showModal()
  await nextTick()
  isCroppieReady.value = false

  if (!croppie) {
    croppie = new Croppie(croppieRef.value, {
      viewport: {width: 300, height: 500},
      boundary: {width: 600, height: 600},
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

  const file = new File([blob], 'background_image.png', {type: 'image/png'})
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
  myBackgroundImage,
  myBackgroundImageFile,
})
</script>

<template>
  <fieldset class="fieldset w-full">
    <label class="label px-1">
      <span class="label-text text-sm font-semibold text-slate-700">聊天背景</span>
      <span class="label-text-alt text-xs text-slate-500">建议竖图</span>
    </label>
    <div class="flex justify-center rounded-2xl border border-dashed border-cyan-200/80 bg-white/72 p-4">
      <div class="avatar relative">
        <div v-if="myBackgroundImage" class="h-44 w-28 overflow-hidden rounded-xl ring-2 ring-cyan-200/75">
          <img :src="myBackgroundImage" class="h-full w-full object-cover" alt="">
        </div>
        <div v-else class="flex h-44 w-28 items-center justify-center rounded-xl bg-slate-100 text-center text-xs text-slate-500">上传背景图</div>
        <div @click="fileInputRef.click()" class="absolute left-0 top-0 flex h-44 w-28 cursor-pointer items-center justify-center rounded-xl bg-black/25 transition hover:bg-black/35">
          <CameraIcon />
        </div>
      </div>
    </div>
  </fieldset>

  <input ref="file-input-ref" type="file" class="hidden" accept="image/*" @change="onFileChange">

  <dialog ref="modal-ref" class="modal">
    <div class="modal-box max-w-2xl border border-slate-200/85 bg-white/96 text-slate-800 transition-none">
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
