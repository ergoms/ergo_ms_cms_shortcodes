<script setup>
import { onMounted, ref } from 'vue'
import { Blocks, Plus } from 'lucide-vue-next'
import WorkspaceFrame from '../WorkspaceFrame.vue'
import { errorMessage, shortcodesService } from '../js/shortcodesService.js'

const templates = ref([])
const loading = ref(true)
const busy = ref(false)
const error = ref('')

async function load() {
  loading.value = true
  error.value = ''
  try {
    templates.value = await shortcodesService.templates()
  } catch (cause) {
    error.value = errorMessage(cause)
  } finally {
    loading.value = false
  }
}
onMounted(load)

async function installDefaults() {
  busy.value = true
  try {
    await shortcodesService.installTemplates()
    await load()
  } catch (cause) {
    error.value = errorMessage(cause)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <WorkspaceFrame active="Templates">
    <header class="cms-heading">
      <div><h1>Шаблоны блоков</h1><p>Задайте содержимое и оформление блоков, которые будут доступны в редакторе.</p></div>
      <div class="cms-actions">
        <button class="btn btn-outline-secondary" type="button" :disabled="busy" @click="installDefaults">Добавить базовые шаблоны</button>
        <RouterLink :to="{ name: 'TemplateEditor', params: { id: 'new' } }" class="btn btn-primary"><Plus :size="17" /> Новый шаблон</RouterLink>
      </div>
    </header>
    <p v-if="error" class="alert alert-danger" role="alert">{{ error }}</p>
    <p v-if="loading" class="cms-empty" role="status">Загрузка шаблонов…</p>
    <p v-else-if="!templates.length" class="cms-empty">Добавьте базовые шаблоны или создайте свой.</p>
    <div v-else class="cms-template-grid">
      <RouterLink v-for="item in templates" :key="item.id" class="cms-panel cms-template-card" :to="{ name: 'TemplateEditor', params: { id: item.id } }">
        <Blocks :size="19" /><strong>{{ item.name }}</strong>
        <small>{{ item.component_type || 'Без типа' }}<span v-if="!item.is_active"> · Скрыт</span></small>
      </RouterLink>
    </div>
  </WorkspaceFrame>
</template>

<style scoped>
.cms-template-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(185px, 1fr)); gap: 14px; }
.cms-template-card { display: grid; gap: 8px; padding: 17px; color: var(--cms-text); }
.cms-template-card:hover { border-color: var(--cms-accent); }
.cms-template-card svg { color: var(--cms-accent); }
.cms-template-card small { color: var(--cms-muted); }
</style>
