<script setup>
import { computed } from 'vue'
import { safeUrl } from '../js/content.js'

const props = defineProps({ component: { type: Object, required: true } })
const data = computed(() => props.component.extra_data)
const href = computed(() => data.value.action === 'goToUrl' ? safeUrl(data.value.href) : '')
const variant = computed(() => ['primary', 'secondary', 'success', 'danger', 'warning', 'info', 'light', 'dark', 'outline-primary']
  .includes(data.value.variant) ? data.value.variant : 'primary')
const classes = computed(() => ['btn', 'btn-' + variant.value, ...props.component.class_list])
</script>

<template>
  <a v-if="href" class="cms-button-block" :class="classes" :href="href"
    :target="data.target === '_self' ? '_self' : '_blank'" rel="noopener noreferrer">
    {{ data.text || component.template_name || 'Кнопка' }}
  </a>
  <button v-else class="cms-button-block" :class="classes" type="button">{{ data.text || component.template_name || 'Кнопка' }}</button>
</template>

<style scoped>
.cms-button-block { justify-self: start; }
</style>
