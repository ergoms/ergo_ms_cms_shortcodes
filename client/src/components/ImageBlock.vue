<script setup>
import { computed } from 'vue'
import { safeUrl } from '../js/content.js'

const props = defineProps({ component: { type: Object, required: true } })
const data = computed(() => props.component.extra_data)
const src = computed(() => safeUrl(data.value.src, { image: true }))

function size(value) {
  const text = String(value ?? '')
  if (/^\d+(px|%|rem|vw)$/.test(text)) return text
  return /^\d+$/.test(text) ? text + 'px' : undefined
}
</script>

<template>
  <img v-if="src" :src="src" :alt="data.alt || ''" :class="[component.class_list, { 'img-fluid': data.fluid, rounded: data.rounded }]"
    :style="{ width: size(data.width), height: size(data.height) }" class="cms-image-block" loading="lazy" />
</template>

<style scoped>
.cms-image-block { display: block; max-width: 100%; object-fit: contain; }
</style>
