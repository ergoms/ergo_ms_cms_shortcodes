<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ArrowLeft, Save } from 'lucide-vue-next'
import WorkspaceFrame from '../WorkspaceFrame.vue'
import ComponentSettings from './ComponentSettings.vue'
import PublicCanvas from '../PublicCanvas.vue'
import { errorMessage, shortcodesService } from '../js/shortcodesService.js'

const route = useRoute()
const router = useRouter()
const id = route.params.id === 'new' ? null : route.params.id
const categories = ref([])
const form = ref({ name: '', component_type: 'Heading', class_list: [], extra_data: {}, is_active: true, icon_name: null, allow_children: false })
const loading = ref(true)
const busy = ref(false)
const error = ref('')
const ready = ref(false)
const preview = computed(() => [{ ...form.value, uid: 'preview', template_name: form.value.name, children: [] }])

onMounted(async () => {
  try {
    categories.value = await shortcodesService.categories()
    if (id) form.value = await shortcodesService.template(id)
    ready.value = true
  } catch (cause) {
    error.value = errorMessage(cause)
  } finally {
    loading.value = false
  }
})

function windowConfirmDelete() {
  if (window.confirm('Удалить этот шаблон?')) submit(true)
}

async function submit(remove) {
  busy.value = true
  error.value = ''
  try {
    if (remove) await shortcodesService.deleteTemplate(id)
    else await shortcodesService.saveTemplate(id, form.value)
    await router.push({ name: 'Templates' })
  } catch (cause) {
    error.value = errorMessage(cause)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <WorkspaceFrame active="Templates">
    <div class="cms-breadcrumb"><RouterLink :to="{ name: 'Templates' }"><ArrowLeft :size="16" /> Шаблоны</RouterLink></div>
    <header class="cms-heading"><div><h1>{{ id ? 'Редактирование шаблона' : 'Новый шаблон' }}</h1></div></header>
    <p v-if="error" class="alert alert-danger" role="alert">{{ error }}</p>
    <p v-if="loading" class="cms-empty" role="status">Загрузка шаблона…</p>
    <div v-else-if="ready" class="cms-template-editor">
      <form class="cms-panel cms-form-panel" @submit.prevent="submit(false)">
        <label class="cms-field">Название<input v-model.trim="form.name" class="form-control" maxlength="100" required /></label>
        <label class="cms-field">Тип блока
          <select v-model="form.component_type" class="form-select" required>
            <option v-for="category in categories" :key="category.id" :value="category.name">{{ category.name }}</option>
          </select>
        </label>
        <label class="form-check mb-3"><input v-model="form.allow_children" class="form-check-input" type="checkbox" /> Разрешить вложенные блоки</label>
        <ComponentSettings :key="form.component_type" :component="form" />
        <div class="cms-actions mt-3">
          <button type="submit" class="btn btn-primary" :disabled="busy"><Save :size="16" /> Сохранить шаблон</button>
          <button v-if="id" type="button" class="btn btn-outline-danger" :disabled="busy"
            @click="windowConfirmDelete">Удалить</button>
        </div>
      </form>
      <section class="cms-panel p-3"><h2 class="mb-3">Предпросмотр блока</h2><PublicCanvas :components="preview" preview /></section>
    </div>
  </WorkspaceFrame>
</template>

<style scoped>
.cms-template-editor { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); align-items: start; gap: 16px; }
@media (max-width: 760px) { .cms-template-editor { grid-template-columns: minmax(0, 1fr); } }
</style>
