<script setup>
import { computed } from 'vue'

const props = defineProps({ component: { type: Object, required: true } })
const width = computed(() => {
  const value = props.component.extra_data.max_width
  return /^\d+(px|%|rem|vw)$/.test(value ?? '') ? value : undefined
})
</script>

<template>
  <section class="cms-rendered-container" :class="component.class_list" :style="{ maxWidth: width }"><slot /></section>
</template>

<style scoped>
.cms-rendered-container { display: grid; align-content: start; gap: 16px; min-width: 0; margin-bottom: 22px; }
</style>
