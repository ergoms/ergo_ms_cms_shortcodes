<script setup>
import { computed, provide } from 'vue'
import RecursiveRenderer from './editor/RecursiveRenderer.vue'

const props = defineProps({
  components: { type: Array, required: true },
  pages: { type: Array, default: () => [] },
  menu: { type: Array, default: () => [] },
  preview: Boolean,
})
provide('cms-navigation-pages', computed(() => props.pages))
provide('cms-navigation-menu', computed(() => props.menu))
provide('cms-preview', computed(() => props.preview))
</script>

<template>
  <div class="cms-rendered-content">
    <RecursiveRenderer v-for="block in components" :key="block.uid" :component="block" />
    <p v-if="preview && !components.length" class="cms-muted small p-2">Здесь появится содержимое страницы.</p>
  </div>
</template>

<style scoped>
.cms-rendered-content { min-width: 0; overflow-wrap: anywhere; }
</style>
