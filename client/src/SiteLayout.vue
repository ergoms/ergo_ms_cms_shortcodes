<script setup>
import { computed, onMounted, ref } from 'vue'
import { Check } from 'lucide-vue-next'
import WorkspaceFrame from './WorkspaceFrame.vue'
import PublicCanvas from './PublicCanvas.vue'
import { errorMessage, shortcodesService } from './js/shortcodesService.js'

const layout = ref(null)
const pages = ref([])
const templates = ref([])
const loading = ref(true)
const busy = ref(false)
const error = ref('')
const notice = ref('')
const headerTemplates = computed(() => templates.value.filter((item) => item.component_type === 'Header' || item.id === layout.value?.header_template))
const footerTemplates = computed(() => templates.value.filter((item) => item.component_type === 'Footer' || item.id === layout.value?.footer_template))
const menu = computed(() => pages.value.filter((page) => page.published && layout.value?.menu_pages.includes(page.id)))
const preview = computed(() => [layout.value?.header_template, layout.value?.footer_template]
  .map((id) => templates.value.find((item) => item.id === id)).filter(Boolean)
  .map((item) => ({ ...item, uid: 'layout-' + item.id, children: [] })))

onMounted(async () => {
  try {
    const [settings, available, drafts] = await Promise.all([
      shortcodesService.layoutEditor(), shortcodesService.templates(), shortcodesService.drafts(),
    ])
    layout.value = settings
    templates.value = available
    pages.value = drafts
  } catch (cause) {
    error.value = errorMessage(cause)
  } finally {
    loading.value = false
  }
})

async function apply() {
  busy.value = true
  error.value = ''
  notice.value = ''
  try {
    await shortcodesService.applyLayout(layout.value)
    notice.value = 'Разметка применена ко всем опубликованным страницам.'
  } catch (cause) {
    error.value = errorMessage(cause)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <WorkspaceFrame active="Layouts">
    <header class="cms-heading"><div><h1>Разметка сайта</h1><p>Шапка, подвал и ссылки, общие для опубликованных страниц.</p></div></header>
    <p v-if="error" class="alert alert-danger" role="alert">{{ error }}</p>
    <p v-if="notice" class="alert alert-success" role="status">{{ notice }}</p>
    <p v-if="loading" class="cms-empty" role="status">Загрузка настроек…</p>
    <div v-else-if="layout" class="cms-layout-editor">
      <form class="cms-panel cms-form-panel" @submit.prevent="apply">
        <label class="cms-field">Шапка
          <select v-model="layout.header_template" class="form-select">
            <option :value="null">Без шапки</option>
            <option v-for="item in headerTemplates" :key="item.id" :value="item.id">{{ item.name }}</option>
          </select>
        </label>
        <label class="cms-field">Подвал
          <select v-model="layout.footer_template" class="form-select">
            <option :value="null">Без подвала</option>
            <option v-for="item in footerTemplates" :key="item.id" :value="item.id">{{ item.name }}</option>
          </select>
        </label>
        <fieldset class="mb-3">
          <legend class="h6">Страницы в меню</legend>
          <label v-for="page in pages" :key="page.id" class="form-check">
            <input v-model="layout.menu_pages" :value="page.id" type="checkbox" class="form-check-input" />
            {{ page.name }} <small v-if="!page.published" class="cms-muted">· появится после публикации</small>
          </label>
          <p v-if="!pages.length" class="cms-muted small">Сначала создайте страницу.</p>
        </fieldset>
        <button type="submit" class="btn btn-primary cms-btn" :disabled="busy"><Check :size="16" /> Применить разметку</button>
      </form>
      <section class="cms-panel p-3"><h2 class="mb-3">Предпросмотр разметки</h2><PublicCanvas :components="preview" :menu="menu" preview /></section>
    </div>
  </WorkspaceFrame>
</template>

<style scoped>
.cms-layout-editor { display: grid; grid-template-columns: minmax(250px, .8fr) minmax(0, 1.2fr); gap: 16px; align-items: start; }
@media (max-width: 760px) { .cms-layout-editor { grid-template-columns: minmax(0, 1fr); } }
</style>
