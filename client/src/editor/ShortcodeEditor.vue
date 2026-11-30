<script setup>
import { computed, ref, watch } from 'vue'
import { onBeforeRouteLeave, onBeforeRouteUpdate, useRoute, useRouter } from 'vue-router'
import { ArrowLeft, ArrowUpRight, Eye, Layers3, Plus, Save, Send, Settings2 } from 'lucide-vue-next'
import WorkspaceFrame from '../WorkspaceFrame.vue'
import PublicCanvas from '../PublicCanvas.vue'
import ComponentSettings from './ComponentSettings.vue'
import EditorTree from './EditorTree.vue'
import { errorMessage, shortcodesService } from '../js/shortcodesService.js'
import { copyBlocks, findBlock, makeBlock, pageStatus, toRows } from '../js/tree.js'

const route = useRoute()
const router = useRouter()
const page = ref(null)
const blocks = ref([])
const templates = ref([])
const selected = ref(null)
const templateId = ref('')
const sourceId = ref('')
const sourcePages = ref([])
const loading = ref(true)
const busy = ref(false)
const error = ref('')
const notice = ref('')
const saved = ref('')
const mode = ref('edit')
const showProperties = ref(false)

const selectedBlock = computed(() => findBlock(blocks.value, selected.value))
const value = computed(() => page.value ? JSON.stringify({ meta: metadata(), rows: toRows(blocks.value, page.value.id) }) : '')
const changed = computed(() => Boolean(page.value && saved.value !== value.value))
const activeTemplate = computed(() => templates.value.find((item) => item.id === templateId.value))
const status = computed(() => page.value && pageStatus(page.value))

function metadata() {
  return { name: page.value.name, slug: page.value.slug, is_homepage: page.value.is_homepage }
}

async function load() {
  if (route.name === 'ShortcodesLegacyEditor') {
    const id = route.query.page
    await router.replace(id && /^\d+$/.test(id)
      ? { name: 'ShortcodeEditor', params: { id } }
      : { name: 'MainShortcodePage' })
    return
  }
  if (route.name !== 'ShortcodeEditor') return
  const id = route.params.id
  loading.value = true
  error.value = ''
  notice.value = ''
  page.value = null
  try {
    const [draft, available, pages] = await Promise.all([
      shortcodesService.draft(id), shortcodesService.templates(), shortcodesService.drafts(),
    ])
    if (route.params.id !== id) return
    page.value = draft
    blocks.value = draft.instances ?? []
    templates.value = available.filter((template) => template.is_active)
    templateId.value = templates.value[0]?.id ?? ''
    sourcePages.value = pages.filter((item) => item.id !== draft.id)
    sourceId.value = ''
    selected.value = blocks.value[0]?.uid ?? null
    saved.value = value.value
  } catch (cause) {
    error.value = errorMessage(cause)
  } finally {
    if (route.params.id === id) loading.value = false
  }
}
watch(() => [route.name, route.params.id], load, { immediate: true })
const confirmLeave = () => !changed.value || window.confirm('Покинуть редактор без сохранения изменений?')
onBeforeRouteLeave(confirmLeave)
onBeforeRouteUpdate((to, from) => to.params.id === from.params.id || confirmLeave())

function addBlock(inside) {
  if (!activeTemplate.value) return
  const block = makeBlock(activeTemplate.value)
  const siblings = inside && selectedBlock.value?.allow_children ? selectedBlock.value.children : blocks.value
  siblings.push(block)
  selected.value = block.uid
}

function removeBlock(nodes, index) {
  const block = nodes[index]
  if (block.children?.length && !window.confirm('Удалить блок и его вложенные блоки?')) return
  if (findBlock([block], selected.value)) selected.value = null
  nodes.splice(index, 1)
}

function shiftBlock(nodes, index, delta) {
  const [block] = nodes.splice(index, 1)
  nodes.splice(index + delta, 0, block)
}

function locate(nodes, uid) {
  for (const [index, node] of nodes.entries()) {
    if (node.uid === uid) return { nodes, index, node }
    const nested = locate(node.children ?? [], uid)
    if (nested) return nested
  }
  return null
}

function moveBlock(uid, targetUid, inside) {
  const source = locate(blocks.value, uid)
  if (!source || findBlock([source.node], targetUid)) return
  source.nodes.splice(source.index, 1)
  const target = locate(blocks.value, targetUid)
  if (inside) target.node.children.push(source.node)
  else target.nodes.splice(target.index, 0, source.node)
}

async function perform(action) {
  busy.value = true
  error.value = ''
  notice.value = ''
  try {
    await action()
  } catch (cause) {
    error.value = errorMessage(cause)
  } finally {
    busy.value = false
  }
}

function replaceFromPage() {
  if (!sourceId.value || !window.confirm('Заменить блоки этой страницы содержимым выбранной страницы?')) return
  perform(async () => {
    const source = await shortcodesService.draft(sourceId.value)
    blocks.value = copyBlocks(source.instances ?? [])
    selected.value = blocks.value[0]?.uid ?? null
  })
}

async function save() {
  page.value = await shortcodesService.updatePage(page.value.id, {
    ...metadata(),
    blocks: toRows(blocks.value, page.value.id),
  })
  saved.value = value.value
}

function saveDraft() {
  perform(async () => {
    await save()
    notice.value = 'Черновик сохранён.'
  })
}

function publish() {
  perform(async () => {
    if (changed.value) await save()
    page.value = await shortcodesService.publish(page.value.id)
    saved.value = value.value
    notice.value = 'Страница опубликована.'
  })
}

function unpublish() {
  if (!window.confirm('Снять страницу с публикации? Публичная ссылка перестанет работать.')) return
  perform(async () => {
    const result = await shortcodesService.unpublish(page.value.id)
    page.value.published = result.published
    notice.value = 'Страница снята с публикации.'
  })
}

function deletePage() {
  if (!window.confirm('Удалить страницу, её черновик и опубликованную версию?')) return
  perform(async () => {
    await shortcodesService.deletePage(page.value.id)
    saved.value = value.value
    await router.push({ name: 'MainShortcodePage' })
  })
}
</script>

<template>
  <WorkspaceFrame>
    <div class="cms-breadcrumb"><RouterLink :to="{ name: 'MainShortcodePage' }"><ArrowLeft :size="16" /> Страницы</RouterLink></div>
    <p v-if="loading" class="cms-empty" role="status">Открываем редактор…</p>
    <p v-else-if="!page" class="cms-empty" role="alert">{{ error }}</p>
    <template v-else>
      <header class="cms-heading">
        <div>
          <h1>{{ page.name }}</h1>
          <div class="cms-editor-state">
            <span class="cms-status" :data-tone="status.tone">{{ status.label }}</span>
            <code>{{ page.full_url }}</code>
            <span v-if="changed" class="cms-dirty">● Несохранённые изменения</span>
          </div>
        </div>
        <div class="cms-actions">
          <a v-if="page.published" :href="page.full_url" target="_blank" rel="noopener" class="btn btn-outline-secondary">
            <ArrowUpRight :size="16" /> На сайте
          </a>
          <button type="button" class="btn btn-outline-secondary" :disabled="busy || !changed" @click="saveDraft"><Save :size="16" /> Сохранить черновик</button>
          <button type="button" class="btn btn-primary" :disabled="busy" @click="publish"><Send :size="16" /> Опубликовать</button>
        </div>
      </header>
      <p v-if="error" class="alert alert-danger" role="alert">{{ error }}</p>
      <p v-if="notice" class="alert alert-success" role="status">{{ notice }}</p>
      <div class="cms-toolbar cms-editor-toolbar">
        <div class="cms-actions" role="group" aria-label="Режим редактора">
          <button type="button" :class="mode === 'edit' ? 'btn-primary' : 'btn-outline-secondary'" class="btn btn-sm"
            :aria-pressed="mode === 'edit'" @click="mode = 'edit'"><Layers3 :size="16" /> Редактор</button>
          <button type="button" :class="mode === 'preview' ? 'btn-primary' : 'btn-outline-secondary'" class="btn btn-sm"
            :aria-pressed="mode === 'preview'" @click="mode = 'preview'"><Eye :size="16" /> Предпросмотр</button>
        </div>
        <button type="button" class="btn btn-outline-secondary btn-sm cms-btn" :aria-expanded="showProperties"
          @click="showProperties = !showProperties"><Settings2 :size="16" /> Параметры страницы</button>
      </div>
      <section v-if="showProperties" class="cms-panel cms-form-panel mb-3" aria-label="Параметры страницы">
        <label class="cms-field">Название<input v-model.trim="page.name" maxlength="100" class="form-control" :disabled="busy" /></label>
        <label class="cms-field">Адрес<input v-model.trim="page.slug" maxlength="100" class="form-control" :disabled="busy || Boolean(page.published_at && page.slug)" /></label>
        <label class="form-check mb-3"><input v-model="page.is_homepage" type="checkbox" class="form-check-input" :disabled="busy" /> Назначить главной при публикации</label>
        <div class="cms-actions">
          <button v-if="page.published" type="button" class="btn btn-outline-secondary btn-sm" :disabled="busy" @click="unpublish">Снять с публикации</button>
          <button type="button" class="btn btn-outline-danger btn-sm" :disabled="busy" @click="deletePage">Удалить страницу</button>
        </div>
      </section>
      <section v-if="mode === 'preview'" class="cms-panel cms-live-preview" aria-label="Предпросмотр черновика">
        <PublicCanvas :components="blocks" preview />
      </section>
      <fieldset v-else :disabled="busy" class="cms-editor-grid">
        <section class="cms-panel" aria-label="Структура и блоки">
          <div class="cms-panel-heading"><h2>Структура страницы</h2></div>
          <div class="cms-editor-side">
            <label v-if="templates.length" class="cms-field">Шаблон блока
              <select v-model="templateId" class="form-select form-select-sm">
                <option v-for="item in templates" :key="item.id" :value="item.id">{{ item.name }}</option>
              </select>
            </label>
            <RouterLink v-else :to="{ name: 'Templates' }">Настроить шаблоны блоков</RouterLink>
            <div v-if="templates.length" class="cms-actions mb-3">
              <button type="button" class="btn btn-outline-primary btn-sm" @click="addBlock(false)"><Plus :size="15" /> Добавить блок</button>
              <button v-if="selectedBlock?.allow_children" type="button" class="btn btn-outline-secondary btn-sm" @click="addBlock(true)">Вложить</button>
            </div>
            <EditorTree v-if="blocks.length" :nodes="blocks" :selected="selected"
              @select="selected = $event" @remove="removeBlock" @shift="shiftBlock" @move="moveBlock" />
            <p v-else class="cms-muted small my-3">Добавьте первый блок.</p>
            <details v-if="sourcePages.length" class="mt-3">
              <summary class="small">Скопировать блоки другой страницы</summary>
              <label class="cms-field mt-2">Страница<select v-model="sourceId" class="form-select form-select-sm">
                <option value="">Выберите страницу</option>
                <option v-for="item in sourcePages" :key="item.id" :value="item.id">{{ item.name }}</option>
              </select></label>
              <button type="button" class="btn btn-outline-secondary btn-sm" :disabled="!sourceId" @click="replaceFromPage">Скопировать блоки</button>
            </details>
          </div>
        </section>
        <section class="cms-panel" aria-label="Холст страницы">
          <div class="cms-panel-heading"><h2>Холст</h2></div>
          <div class="cms-editor-canvas"><PublicCanvas :components="blocks" preview /></div>
        </section>
        <section class="cms-panel" aria-label="Настройки выбранного блока">
          <div class="cms-panel-heading"><h2>Настройки блока</h2></div>
          <div class="cms-editor-side">
            <ComponentSettings v-if="selectedBlock" :key="selectedBlock.uid" :component="selectedBlock" />
            <p v-else class="cms-muted small">Выберите блок в структуре страницы.</p>
          </div>
        </section>
      </fieldset>
    </template>
  </WorkspaceFrame>
</template>

<style scoped>
.cms-editor-state { display: flex; align-items: center; gap: 11px; flex-wrap: wrap; color: var(--cms-muted); }
.cms-dirty { font-size: .8rem; color: #8a5d19; }
.cms-editor-toolbar { justify-content: space-between; padding: 0; margin-bottom: 14px; }
.cms-editor-grid { display: grid; grid-template-columns: minmax(250px, .9fr) minmax(280px, 1.75fr) minmax(235px, .85fr); align-items: start; gap: 13px; min-width: 0; }
.cms-editor-grid section { min-width: 0; }
.cms-editor-side, .cms-editor-canvas, .cms-live-preview { padding: 14px; }
.cms-editor-canvas { min-height: 385px; overflow-wrap: anywhere; }
.cms-live-preview { min-height: 380px; }
summary { cursor: pointer; color: var(--cms-muted); }
@media (max-width: 1140px) { .cms-editor-grid { grid-template-columns: minmax(235px, 1fr) minmax(280px, 1.7fr); } }
@media (max-width: 800px) { .cms-editor-grid { grid-template-columns: minmax(0, 1fr); } }
</style>
