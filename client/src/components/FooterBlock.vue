<script setup>
defineProps({ component: { type: Object, required: true } })
</script>

<template>
  <footer class="cms-site-footer" :class="component.class_list">
    <div>{{ component.extra_data.text || '© ' + new Date().getFullYear() }}<slot /></div>
  </footer>
</template>

<style scoped>
.cms-site-footer { padding: 24px clamp(18px, 5vw, 64px); background: #13263a; color: #e4edf7; }
.cms-site-footer > div { max-width: 1032px; margin: auto; }
</style>
