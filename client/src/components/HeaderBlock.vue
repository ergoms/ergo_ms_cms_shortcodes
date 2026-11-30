<script setup>
import { computed, inject, ref } from 'vue'
import { Search } from 'lucide-vue-next'
import { safeUrl } from '../js/content.js'

const props = defineProps({ component: { type: Object, required: true } })
const pages = inject('cms-navigation-pages')
const menu = inject('cms-navigation-menu')
const query = ref('')
const links = computed(() => {
  const configured = props.component.extra_data.links
  const staticLinks = Array.isArray(configured) ? configured.map((link) => ({
    label: link?.title, href: safeUrl(link?.to),
  })).filter((link) => link.label && link.href) : []
  return [...staticLinks, ...(menu?.value ?? []).map((page) => ({
    label: page.name, href: safeUrl(page.full_url),
  }))]
})
const matches = computed(() => {
  const term = query.value.trim().toLowerCase()
  return term ? (pages?.value ?? []).filter((page) => page.name.toLowerCase().includes(term)).slice(0, 8) : []
})
</script>

<template>
  <header class="cms-site-header" :class="component.class_list">
    <div class="cms-site-inner">
      <a href="/shortcodes/home" class="cms-site-brand">{{ component.extra_data.brand || 'ERGO MS' }}</a>
      <nav v-if="links.length" aria-label="Навигация сайта">
        <a v-for="(item, index) in links" :key="index" :href="item.href">{{ item.label }}</a>
      </nav>
      <label v-if="pages?.length" class="cms-site-search"><Search :size="16" />
        <input v-model="query" aria-label="Поиск по сайту" placeholder="Поиск" type="search" @keydown.escape="query = ''" />
        <ul v-if="matches.length" class="cms-search-results">
          <li v-for="item in matches" :key="item.id"><a :href="safeUrl(item.full_url)">{{ item.name }}</a></li>
        </ul>
      </label>
    </div>
    <slot />
  </header>
</template>

<style scoped>
.cms-site-header { background: #13263a; color: #f7fbff; }
.cms-site-inner { max-width: 1160px; display: flex; flex-wrap: wrap; gap: 14px 27px; align-items: center; margin: auto; padding: 16px clamp(18px, 5vw, 64px); }
a { color: inherit; text-decoration: none; }
a:hover { text-decoration: underline; }
.cms-site-brand { font-size: 1.13rem; font-weight: 760; margin-right: auto; }
nav { display: flex; flex-wrap: wrap; gap: 16px; font-size: .9rem; }
.cms-site-search { position: relative; display: flex; align-items: center; gap: 7px; }
input { width: 125px; padding: 5px 8px; border: 1px solid #526579; border-radius: 6px; background: #fff; color: #152438; }
.cms-search-results { position: absolute; z-index: 5; top: 100%; right: 0; min-width: 210px; list-style: none; padding: 10px; border-radius: 8px; background: #fff; color: #152438; box-shadow: 0 5px 25px #13263a33; }
.cms-search-results a { display: block; padding: 5px; }
@media (max-width: 570px) { .cms-site-inner nav { order: 3; width: 100%; } }
</style>
