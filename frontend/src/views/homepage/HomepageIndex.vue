<script setup>
import {computed, nextTick, onBeforeUnmount, onMounted, ref, useTemplateRef, watch} from "vue";
import api from "@/js/http/api.js";
import Character from "@/components/character/Character.vue";
import {useRoute} from "vue-router";

const characters = ref([])
const isLoading = ref(false)
const hasCharacters = ref(true)
const sentinelRef = useTemplateRef('sentinel-ref')
const route = useRoute()
const pageTitle = computed(() => {
  if (route.query.q) return `搜索：${route.query.q}`
  return '发现角色'
})

function checkSentinelVisible() {  // 判断哨兵是否能被看到
  if (!sentinelRef.value) return false

  const rect = sentinelRef.value.getBoundingClientRect()
  return rect.top < window.innerHeight && rect.bottom > 0
}

async function loadMore() {
  if (isLoading.value || !hasCharacters.value) return
  isLoading.value = true

  let newCharacters = []
  try {
    const res = await api.get('/api/homepage/index/', {
      params: {
        items_count: characters.value.length,
        search_query: route.query.q || '',
      }
    })
    const data = res.data
    if (data.result === 'success') {
      newCharacters = data.characters
    }
  } catch (err) {
  } finally {
    isLoading.value = false
    if (newCharacters.length === 0) {
      hasCharacters.value = false
    } else {
      characters.value.push(...newCharacters)
      await nextTick()

      if (checkSentinelVisible()) {
        await loadMore()
      }
    }
  }
}

let observer = null
onMounted(async () => {
  await loadMore()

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

  observer.observe(sentinelRef.value)
})

function reset() {
  characters.value = []
  isLoading.value = false
  hasCharacters.value = true
  loadMore()
}

watch(() => route.query.q, newQ => {
  reset()
})

onBeforeUnmount(() => {
  observer?.disconnect()
})
</script>

<template>
  <div class="app-page">
    <section class="app-panel p-5 md:p-6">
      <div class="flex flex-wrap items-end justify-between gap-4">
        <div>
          <div class="app-chip">Homepage</div>
          <h1 class="app-title mt-3">{{ pageTitle }}</h1>
          <p class="app-subtitle">探索社区最新 AI 角色，点击卡片即可开始对话。</p>
        </div>
        <div class="rounded-2xl border border-slate-200/80 bg-white/80 px-4 py-3 text-right">
          <div class="text-xs font-semibold uppercase tracking-wide text-slate-500">已加载</div>
          <div class="text-2xl font-black text-slate-900">{{ characters.length }}</div>
        </div>
      </div>
    </section>

    <section class="mt-7">
      <div class="grid w-full grid-cols-[repeat(auto-fill,minmax(248px,1fr))] gap-7">
        <Character
          v-for="character in characters"
          :key="character.id"
          :character="character"
        />
      </div>
    </section>

    <div ref="sentinel-ref" class="h-2 mt-8"></div>
    <div v-if="isLoading" class="mx-auto mt-4 w-fit rounded-full border border-slate-300/80 bg-white/85 px-4 py-1 text-sm text-slate-600">加载中...</div>
    <div v-else-if="!hasCharacters" class="mx-auto mt-4 w-fit rounded-full border border-slate-300/80 bg-white/85 px-4 py-1 text-sm text-slate-600">没有更多角色了</div>
    <div v-else-if="characters.length === 0" class="mx-auto mt-4 w-fit rounded-full border border-slate-300/80 bg-white/85 px-4 py-1 text-sm text-slate-600">暂无可展示角色</div>
    </div>
</template>

<style scoped>

</style>
