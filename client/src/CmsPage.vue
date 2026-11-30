<script setup>
import { computed, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import PublicCanvas from './PublicCanvas.vue'
import { shortcodesService } from './js/shortcodesService.js'

const route = useRoute()
const page = ref(null)
const state = ref('loading')
const pages = ref([])
const layout = ref(null)
const menu = computed(() => pages.value.filter(({ id }) => layout.value?.menu_pages?.includes(id)))
const placement = (block) => block.placement ?? (block.component_type === 'Footer' ? 'footer' : 'header')
const header = computed(() => (layout.value?.blocks ?? []).filter((block) => placement(block) === 'header'))
const footer = computed(() => (layout.value?.blocks ?? []).filter((block) => placement(block) === 'footer'))

watch(() => route.params.parts, async (parts, _, onCleanup) => {
  let current = true
  onCleanup(() => { current = false })
  state.value = 'loading'
  try {
    const path = Array.isArray(parts) ? parts.join('/') : String(parts ?? 'home')
    const result = await shortcodesService.publicPage(path)
    if (!current) return
    if (result.status === 404) {
      state.value = 'missing'
      return
    }
    const [siteLayout, publicPages] = await Promise.all([
      shortcodesService.publicLayout(), shortcodesService.publicPages(),
    ])
    if (!current) return
    page.value = result.data
    layout.value = siteLayout
    pages.value = publicPages
    state.value = 'ready'
  } catch {
    if (current) state.value = 'error'
  }
}, { immediate: true })
</script>

<template>
  <main class="cms-public">
    <div v-if="state === 'loading'" class="cms-public-message" role="status">Загрузка страницы…</div>
    <div v-else-if="state === 'missing'" class="cms-public-message"><h1>Страница не найдена</h1><RouterLink to="/shortcodes/home">На главную</RouterLink></div>
    <div v-else-if="state === 'error'" class="cms-public-message" role="alert"><h1>Страница временно недоступна</h1></div>
    <template v-else>
      <PublicCanvas :components="header" :pages="pages" :menu="menu" />
      <article :aria-label="page.name" class="cms-public-article">
        <PublicCanvas :components="page.instances" :pages="pages" :menu="menu" />
      </article>
      <PublicCanvas :components="footer" :pages="pages" :menu="menu" />
    </template>
  </main>
</template>

<style scoped>
.cms-public { display: flex; flex-direction: column; min-height: 100vh; color: #152438; background: #f4f7fa; }
.cms-public-message { max-width: 900px; margin: auto; padding: 60px 22px; }
.cms-public-article { flex: 1; width: 100%; max-width: 1160px; margin: 0 auto; padding: clamp(26px, 5vw, 78px) clamp(18px, 5vw, 64px); }
</style>
