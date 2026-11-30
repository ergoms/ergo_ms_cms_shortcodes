<script setup>
import { computed, onMounted, ref } from 'vue'
import { ArrowUpRight, FileText, Pencil, Plus, Search } from 'lucide-vue-next'
import WorkspaceFrame from './WorkspaceFrame.vue'
import { errorMessage, shortcodesService } from './js/shortcodesService.js'
import { pageStatus } from './js/tree.js'

const pages = ref([])
const query = ref('')
const filter = ref('all')
const loading = ref(true)
const error = ref('')
const counts = computed(() => ({
  all: pages.value.length,
  published: pages.value.filter((page) => page.published).length,
  draft: pages.value.filter((page) => !page.published).length,
}))
const filters = [
  { key: 'all', label: 'Все страницы' },
  { key: 'published', label: 'Опубликованные' },
  { key: 'draft', label: 'Черновики' },
]
const visible = computed(() => {
  const text = query.value.trim().toLowerCase()
  return pages.value.filter((page) => {
    const matchesStatus = filter.value === 'all' || (filter.value === 'published' ? page.published : !page.published)
    return matchesStatus && [page.name, page.slug].some((value) => value?.toLowerCase().includes(text))
  })
})

async function load() {
  loading.value = true
  error.value = ''
  try {
    pages.value = await shortcodesService.drafts()
  } catch (cause) {
    error.value = errorMessage(cause)
  } finally {
    loading.value = false
  }
}
onMounted(load)
</script>

<template>
  <WorkspaceFrame>
    <header class="cms-heading">
      <div>
        <h1>Страницы сайта</h1>
        <p>Создавайте страницы из блоков и публикуйте готовые версии.</p>
      </div>
      <RouterLink :to="{ name: 'CreatePage' }" class="btn btn-primary cms-btn"><Plus :size="17" /> Новая страница</RouterLink>
    </header>

    <section class="cms-panel" aria-label="Каталог страниц">
      <div class="cms-toolbar cms-catalog-toolbar">
        <div class="cms-catalog-filter" role="group" aria-label="Фильтр по статусу">
          <button v-for="item in filters" :key="item.key" type="button" :aria-pressed="filter === item.key"
            :class="{ active: filter === item.key }" @click="filter = item.key">
            {{ item.label }} <span>{{ counts[item.key] }}</span>
          </button>
        </div>
        <label class="cms-search"><Search :size="17" /><input v-model="query" class="form-control" type="search"
          aria-label="Поиск страниц" placeholder="Название или адрес" /></label>
      </div>
      <p v-if="loading" class="cms-empty" role="status">Загрузка страниц…</p>
      <div v-else-if="error" class="cms-empty" role="alert">{{ error }} <button class="btn btn-link" @click="load">Повторить</button></div>
      <p v-else-if="!visible.length" class="cms-empty">{{ pages.length ? 'По этому запросу ничего не найдено.' : 'Здесь появятся созданные страницы.' }}</p>
      <div v-else class="table-responsive">
        <table class="table align-middle">
          <thead><tr><th scope="col">Страница</th><th scope="col">Адрес</th><th scope="col">Статус</th><th scope="col">Действия</th></tr></thead>
          <tbody>
            <tr v-for="page in visible" :key="page.id">
              <td>
                <RouterLink class="cms-page-name" :to="{ name: 'ShortcodeEditor', params: { id: page.id } }">
                  <span class="cms-page-icon"><FileText :size="19" /></span>
                  <strong>{{ page.name }} <small v-if="page.is_homepage">Главная</small></strong>
                </RouterLink>
              </td>
              <td><code class="cms-address">{{ page.full_url }}</code></td>
              <td><span class="cms-status" :data-tone="pageStatus(page).tone">{{ pageStatus(page).label }}</span></td>
              <td>
                <div class="cms-actions">
                  <RouterLink class="btn btn-outline-secondary btn-sm cms-icon-button" :aria-label="'Редактировать ' + page.name"
                    :to="{ name: 'ShortcodeEditor', params: { id: page.id } }"><Pencil :size="15" /></RouterLink>
                  <a v-if="page.published" class="btn btn-outline-secondary btn-sm cms-icon-button"
                    :href="page.full_url" target="_blank" rel="noopener" :aria-label="'Открыть ' + page.name">
                    <ArrowUpRight :size="16" />
                  </a>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>
  </WorkspaceFrame>
</template>

<style scoped>
.cms-catalog-toolbar { justify-content: space-between; border-bottom: 1px solid var(--cms-border); }
.cms-catalog-filter { display: flex; flex-wrap: wrap; gap: 5px; }
.cms-catalog-filter button { border: 0; border-radius: 8px; background: none; color: var(--cms-muted); padding: 8px 11px; font-size: .86rem; font-weight: 650; }
.cms-catalog-filter button.active { background: #3158cf16; color: var(--cms-accent); }
.cms-catalog-filter span { opacity: .8; padding-left: 3px; }
.cms-search { position: relative; color: var(--cms-muted); }
.cms-search svg { position: absolute; left: 12px; top: 11px; }
.cms-search input { min-width: 225px; padding-left: 37px; }
.cms-page-name { display: flex; gap: 10px; align-items: center; color: var(--cms-text); min-width: 175px; }
.cms-page-name strong { font-weight: 680; }
.cms-page-name small { display: block; color: var(--cms-muted); font-weight: 500; font-size: .74rem; }
.cms-page-icon { height: 36px; width: 36px; display: grid; place-items: center; background: #3158cf14; color: var(--cms-accent); border-radius: 10px; flex: none; }
.cms-address { color: var(--cms-muted); overflow-wrap: anywhere; }
</style>
