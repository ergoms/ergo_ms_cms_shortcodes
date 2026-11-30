<script setup>
import { computed, ref, watch } from 'vue'
import PageCardBlock from './PageCardBlock.vue'
import { shortcodesService } from '../js/shortcodesService.js'

const props = defineProps({ component: { type: Object, required: true } })
const pages = ref([])
const failed = ref(false)
const cols = computed(() => Math.min(4, Math.max(1, Number(props.component.extra_data.cols) || 3)))
const limit = computed(() => Math.min(20, Math.max(1, Number(props.component.extra_data.limit) || 6)))
const latest = computed(() => props.component.extra_data.show_latest ?? Boolean(props.component.extra_data.category_id))

watch([latest, limit], async ([show, count], _, onCleanup) => {
  let current = true
  onCleanup(() => { current = false })
  pages.value = []
  failed.value = false
  if (!show) return
  try {
    const results = await shortcodesService.latestPages(count)
    if (current) pages.value = results
  } catch {
    if (current) failed.value = true
  }
}, { immediate: true })
</script>

<template>
  <div class="cms-render-grid" :class="component.class_list" :style="{ '--cms-columns': cols }">
    <slot />
    <PageCardBlock v-for="page in pages" :key="page.id" :component="{
      class_list: [], extra_data: { title: page.name, path: page.full_url, image: page.preview_image },
    }" />
    <p v-if="failed" class="small" role="status">Не удалось загрузить последние страницы.</p>
  </div>
</template>

<style scoped>
.cms-render-grid { display: grid; grid-template-columns: repeat(var(--cms-columns), minmax(0, 1fr)); gap: 14px; margin: 10px 0 24px; }
@media (max-width: 700px) { .cms-render-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (max-width: 480px) { .cms-render-grid { grid-template-columns: minmax(0, 1fr); } }
</style>
