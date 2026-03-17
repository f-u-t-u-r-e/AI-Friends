<script setup>
import {ref, useTemplateRef} from "vue";
import {useUserStore} from "@/stores/user.js";
import UpdateIcon from "@/components/character/icons/UpdateIcon.vue";
import RemoveIcon from "@/components/character/icons/RemoveIcon.vue";
import api from "@/js/http/api.js";
import ChatField from "@/components/character/chat_field/ChatField.vue";
import {useRouter} from "vue-router";
import {getUserAvatar, onUserAvatarError} from "@/js/user/avatar.js";

const props = defineProps(['character', 'canEdit', 'canRemoveFriend', 'friendId'])
const emit = defineEmits(['remove'])
const isHover = ref(false)
const user = useUserStore()
const router = useRouter()

async function handleRemoveCharacter() {
  try {
    const res = await api.post('/api/create/character/remove/', {
      character_id: props.character.id,
    })
    if (res.data.result === 'success') {
      emit('remove', props.character.id)
    }
  } catch (err) {
  }
}

async function handleRemoveFriend() {
  try {
    const res = await api.post('/api/friend/remove/', {
      friend_id: props.friendId,
    })
    if (res.data.result === 'success') {
      emit('remove', props.friendId)
    }
  } catch (err) {
  }
}

const chatFieldRef = useTemplateRef('chat-field-ref')
const friend = ref(null)

async function openChatField() {
  if (!user.isLogin()) {
    await router.push({
      name: 'user-account-login-index'
    })
  } else {
    try {
      const res = await api.post('/api/friend/get_or_create/', {
        character_id: props.character.id,
      })
      const data = res.data
      if (data.result === 'success') {
        friend.value = data.friend
        chatFieldRef.value.showModal()
      }
    } catch (err) {
    }
  }
}
</script>

<template>
  <article class="w-full">
    <div class="group relative cursor-pointer overflow-hidden rounded-3xl border border-slate-200/75 bg-white/80 shadow-[0_18px_40px_rgba(2,8,23,0.12)] transition duration-300 hover:-translate-y-1 hover:shadow-[0_24px_46px_rgba(2,8,23,0.16)]" @mouseover="isHover=true" @mouseout="isHover=false" @click="openChatField">
      <div class="relative h-[26rem] w-full">
        <img :src="character.background_image" class="h-full w-full object-cover transition-transform duration-500" :class="{'scale-110': isHover}" alt="">
        <div class="absolute inset-x-0 bottom-0 h-2/3 bg-gradient-to-t from-black/70 via-black/35 to-transparent"></div>

        <div v-if="canEdit && character.author.user_id === user.id" class="absolute right-2 top-2 flex flex-col gap-1">
          <RouterLink @click.stop :to="{name: 'update-character', params: {character_id: character.id}}" class="btn btn-circle btn-sm border-none bg-black/25 text-white hover:bg-black/45">
            <UpdateIcon />
          </RouterLink>
          <button @click.stop="handleRemoveCharacter" class="btn btn-circle btn-sm border-none bg-black/25 text-white hover:bg-black/45">
            <RemoveIcon />
          </button>
        </div>

        <div v-if="canRemoveFriend" class="absolute right-2 top-2">
          <button @click.stop="handleRemoveFriend" class="btn btn-circle btn-sm border-none bg-black/25 text-white hover:bg-black/45">
            <RemoveIcon />
          </button>
        </div>

        <div class="absolute left-4 top-[13.5rem] avatar">
          <div class="w-16 rounded-full ring-4 ring-white shadow-md">
            <img :src="character.photo" alt="">
          </div>
        </div>
        <div class="absolute left-24 right-4 top-[14.6rem] text-white text-lg font-black tracking-tight line-clamp-1 break-all">
          {{ character.name }}
        </div>
        <div class="absolute left-4 right-4 top-[18rem] text-sm leading-6 text-white/95 line-clamp-4 break-all">
          {{ character.profile }}
        </div>
      </div>
    </div>
    <RouterLink :to="{name: 'user-space-index', params: {user_id: character.author.user_id}}" class="mt-3 flex items-center gap-2 rounded-full border border-slate-200/75 bg-white/85 px-3 py-2 transition hover:bg-white">
      <div class="avatar shrink-0">
        <div class="w-7 rounded-full ring-2 ring-slate-200/70">
          <img :src="getUserAvatar(character.author.photo)" @error="onUserAvatarError" alt="">
        </div>
      </div>
      <div class="text-sm font-medium text-slate-700 line-clamp-1 break-all">{{ character.author.username }}</div>
    </RouterLink>
    <ChatField ref="chat-field-ref" :friend="friend" />
  </article>
</template>

<style scoped>

</style>
