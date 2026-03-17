<script setup>
import {nextTick, onBeforeUnmount, onMounted, ref, useTemplateRef} from "vue";
import Character from "@/components/character/Character.vue";
import api from "@/js/http/api.js";

const friends = ref([])
const isLoading = ref(false)
const hasFriends = ref(true)
const sentinelRef = useTemplateRef('sentinel-ref')

function checkSentinelVisible() {  // 判断哨兵是否能被看到
  if (!sentinelRef.value) return false

  const rect = sentinelRef.value.getBoundingClientRect()
  return rect.top < window.innerHeight && rect.bottom > 0
}

async function loadMore() {
  if (isLoading.value || !hasFriends.value) return
  isLoading.value = true

  let newFriends = []
  try {
    const res = await api.get('/api/friend/get_list/', {
      params: {
        items_count: friends.value.length,
      }
    })
    const data = res.data
    if (data.result === 'success') {
      newFriends = data.friends
    }
  } catch (err) {
  } finally {
    isLoading.value = false
    if (newFriends.length === 0) {
      hasFriends.value = false
    } else {
      friends.value.push(...newFriends)
      await nextTick()

      if (checkSentinelVisible()) {
        await loadMore()
      }
    }
  }
}

let observer = null
onMounted(async () => {
  await loadMore()  // 加载新元素

  observer = new IntersectionObserver(
    entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          loadMore()
        }
      })
    },
    {root: null, rootMargin: '2px', threshold: 0}
  )

  //监听哨兵元素， 每次哨兵被看到时，都会触发一次
  observer.observe(sentinelRef.value)
})

function removeFriend(friendId) {
  friends.value = friends.value.filter(f => f.id !== friendId)
}

onBeforeUnmount(() => {
  observer?.disconnect()  // 解绑监听器
})
</script>

<template>
  <div class="app-page">
    <section class="app-panel p-5 md:p-6">
      <div class="flex flex-wrap items-end justify-between gap-4">
        <div>
          <div class="app-chip">Friends</div>
          <h1 class="app-title mt-3">好友列表</h1>
          <p class="app-subtitle">管理你已添加的 AI 好友，移除后可从主页重新添加。</p>
        </div>
        <div class="rounded-2xl border border-slate-200/80 bg-white/80 px-4 py-3 text-right">
          <div class="text-xs font-semibold uppercase tracking-wide text-slate-500">好友数</div>
          <div class="text-2xl font-black text-slate-900">{{ friends.length }}</div>
        </div>
      </div>
    </section>

    <section class="mt-7">
      <div class="grid w-full grid-cols-[repeat(auto-fill,minmax(248px,1fr))] gap-7">
        <Character
          v-for="friend in friends"
          :key="friend.id"
          :character="friend.character"
          :canRemoveFriend="true"
          :friendId="friend.id"
          @remove="removeFriend"
        />
      </div>
    </section>

    <div ref="sentinel-ref" class="h-2 mt-8"></div>
    <div v-if="isLoading" class="mx-auto mt-4 w-fit rounded-full border border-slate-300/80 bg-white/85 px-4 py-1 text-sm text-slate-600">加载中...</div>
    <div v-else-if="!hasFriends" class="mx-auto mt-4 w-fit rounded-full border border-slate-300/80 bg-white/85 px-4 py-1 text-sm text-slate-600">没有更多聊天了</div>
    <div v-else-if="friends.length === 0" class="mx-auto mt-4 w-fit rounded-full border border-slate-300/80 bg-white/85 px-4 py-1 text-sm text-slate-600">你还没有添加好友</div>
    </div>
</template>

<style scoped>

</style>
