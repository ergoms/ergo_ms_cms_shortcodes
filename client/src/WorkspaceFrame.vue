<script setup>
import { Braces, Files, Blocks, PanelTop } from 'lucide-vue-next'
import './workspace.css'

const tabs = [
  { route: 'MainShortcodePage', text: 'Страницы', icon: Files },
  { route: 'Templates', text: 'Шаблоны', icon: Blocks },
  { route: 'Layouts', text: 'Разметка', icon: PanelTop },
]
defineProps({ active: { type: String, default: 'MainShortcodePage' } })
</script>

<template>
  <div class="cms-workspace">
    <nav class="cms-navigation" aria-label="Конструктор сайта">
      <RouterLink class="cms-brand" :to="{ name: 'MainShortcodePage' }">
        <span class="cms-brand-mark"><Braces :size="18" /></span>
        Конструктор сайта
      </RouterLink>
      <div class="cms-tabs">
        <RouterLink v-for="tab in tabs" :key="tab.route" :to="{ name: tab.route }"
          :class="{ 'cms-tab-active': active === tab.route }">
          <component :is="tab.icon" :size="16" /> {{ tab.text }}
        </RouterLink>
      </div>
    </nav>
    <slot />
  </div>
</template>
