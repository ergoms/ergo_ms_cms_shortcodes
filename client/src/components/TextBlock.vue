<script setup>
import { computed } from 'vue'
import { safeHtml } from '../js/content.js'

const props = defineProps({ component: { type: Object, required: true } })
const text = computed(() => String(props.component.extra_data.text ?? 'Текстовый блок'))
const html = computed(() => props.component.extra_data.html === true || /<\/?[a-z][\s\S]*>/i.test(text.value))
const clean = computed(() => html.value ? safeHtml(text.value) : '')
</script>

<template>
  <div v-if="html" class="cms-text-block" :class="component.class_list" v-html="clean" />
  <p v-else class="cms-text-block" :class="component.class_list">{{ text }}</p>
</template>

<style scoped>
.cms-text-block { line-height: 1.6; white-space: pre-line; margin-bottom: 0; }
</style>
