<script setup>
import { ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ArrowLeft, ArrowRight } from 'lucide-vue-next'
import WorkspaceFrame from '../WorkspaceFrame.vue'
import { errorMessage, shortcodesService } from '../js/shortcodesService.js'

const router = useRouter()
const name = ref('')
const slug = ref('')
const homepage = ref(false)
const slugEdited = ref(false)
const busy = ref(false)
const error = ref('')
const letters = 'абвгдеёжзийклмнопрстуфхцчшщъыьэюя'
const latin = ['a', 'b', 'v', 'g', 'd', 'e', 'yo', 'zh', 'z', 'i', 'y', 'k', 'l', 'm', 'n', 'o', 'p', 'r', 's', 't', 'u', 'f', 'kh', 'ts', 'ch', 'sh', 'shch', '', 'y', '', 'e', 'yu', 'ya']
watch(name, (value) => {
  if (slugEdited.value) return
  slug.value = [...value.toLowerCase()].map((letter) => latin[letters.indexOf(letter)] ?? letter)
    .join('').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 100)
})

async function create() {
  busy.value = true
  error.value = ''
  try {
    const page = await shortcodesService.createPage({ name: name.value.trim(), slug: slug.value, is_homepage: homepage.value })
    await router.push({ name: 'ShortcodeEditor', params: { id: page.id } })
  } catch (cause) {
    error.value = errorMessage(cause)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <WorkspaceFrame>
    <div class="cms-breadcrumb"><RouterLink :to="{ name: 'MainShortcodePage' }"><ArrowLeft :size="16" /> Страницы</RouterLink></div>
    <header class="cms-heading"><div><h1>Новая страница</h1><p>Укажите название и адрес для будущей публикации.</p></div></header>
    <form class="cms-panel cms-form-panel" @submit.prevent="create">
      <label class="cms-field">Название<input v-model.trim="name" class="form-control" placeholder="Например, О проекте" maxlength="100" required /></label>
      <label class="cms-field">Адрес
        <span class="input-group"><span class="input-group-text">/shortcodes/</span>
          <input v-model.trim="slug" class="form-control" placeholder="o-proekte" maxlength="100" pattern="[a-zA-Z0-9_\-]+" required @input="slugEdited = true" />
        </span>
        <small>После первой публикации адрес закрепляется.</small>
      </label>
      <label class="form-check mb-3"><input v-model="homepage" type="checkbox" class="form-check-input" /> Назначить главной при публикации</label>
      <p v-if="error" class="alert alert-danger" role="alert">{{ error }}</p>
      <button type="submit" class="btn btn-primary cms-btn" :disabled="busy">Создать черновик <ArrowRight :size="16" /></button>
    </form>
  </WorkspaceFrame>
</template>
