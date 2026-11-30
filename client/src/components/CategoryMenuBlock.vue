<script setup>
import { computed, inject } from 'vue'
import { safeUrl } from '../js/content.js'

const props = defineProps({ component: { type: Object, required: true } })
const menu = inject('cms-navigation-menu')
const vertical = computed(() => props.component.extra_data.mode === 'v')
</script>

<template>
  <nav v-if="menu?.length" aria-label="Страницы сайта">
    <ul class="cms-page-menu" :class="{ vertical }">
      <li v-for="page in menu" :key="page.id"><a :href="safeUrl(page.full_url)">{{ page.name }}</a></li>
    </ul>
  </nav>
</template>

<style scoped>
.cms-page-menu { list-style: none; display: flex; flex-wrap: wrap; padding: 0; gap: 12px; }
.cms-page-menu.vertical { flex-direction: column; }
</style>
