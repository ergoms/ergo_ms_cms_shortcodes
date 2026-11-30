<script setup>
import { computed } from 'vue'
import { ArrowUpRight } from 'lucide-vue-next'
import { safeUrl } from '../js/content.js'

const props = defineProps({ component: { type: Object, required: true } })
const data = computed(() => props.component.extra_data)
const href = computed(() => safeUrl(data.value.path))
const image = computed(() => safeUrl(data.value.image, { image: true }))
</script>

<template>
  <component :is="href ? 'a' : 'div'" class="cms-page-card" :class="component.class_list" :href="href || undefined">
    <img v-if="image" :src="image" alt="" loading="lazy" />
    <div><strong>{{ data.title || 'Страница' }}</strong><ArrowUpRight v-if="href" :size="17" /></div>
    <p v-if="data.description">{{ data.description }}</p>
  </component>
</template>

<style scoped>
.cms-page-card { display: block; color: #152438; background: #fff; border: 1px solid #dbe4ed; border-radius: 14px; padding: 18px; text-decoration: none; height: 100%; }
.cms-page-card[href]:hover { border-color: #3158cf; }
.cms-page-card div { display: flex; justify-content: space-between; gap: 8px; }
.cms-page-card img { width: 100%; max-height: 170px; object-fit: cover; border-radius: 8px; margin-bottom: 12px; }
.cms-page-card p { margin: 8px 0 0; color: #56657b; font-size: .92em; }
</style>
