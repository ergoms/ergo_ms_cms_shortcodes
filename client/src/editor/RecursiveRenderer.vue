<script setup>
import { computed, inject } from 'vue'
import { componentMap, defaultRenderer } from '../js/index.js'

defineOptions({ name: 'RecursiveRenderer' })
const props = defineProps({ component: { type: Object, required: true } })
const preview = inject('cms-preview')
const renderer = computed(() => Object.hasOwn(componentMap, props.component.component_type)
  ? componentMap[props.component.component_type]
  : defaultRenderer)
const block = computed(() => ({
  ...props.component,
  class_list: Array.isArray(props.component.class_list) ? props.component.class_list : [],
  extra_data: props.component.extra_data && !Array.isArray(props.component.extra_data)
    && typeof props.component.extra_data === 'object' ? props.component.extra_data : {},
}))
</script>

<template>
  <component v-if="block.is_active !== false" :is="renderer" :component="block">
    <RecursiveRenderer v-for="child in block.children ?? []" :key="child.uid" :component="child" />
  </component>
  <p v-else-if="preview" class="text-muted small">Скрытый блок · {{ block.template_name }}</p>
</template>
