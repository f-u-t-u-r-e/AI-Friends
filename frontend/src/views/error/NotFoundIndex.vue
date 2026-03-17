<template>
  <div class="app-page flex min-h-[70vh] items-center justify-center">
    <div class="app-panel max-w-xl p-8 text-center md:p-12">
      <div class="text-6xl font-black text-slate-900 md:text-7xl">404</div>
      <h1 class="mt-3 text-2xl font-black tracking-tight">页面不存在</h1>
      <p class="mt-2 text-sm text-slate-600 md:text-base">你访问的地址可能已变更或已被删除。</p>
      <RouterLink :to="{name: 'homepage-index'}" class="btn btn-neutral mt-6">返回首页</RouterLink>
    </div>
  </div>
</template>

<style scoped>

</style>
