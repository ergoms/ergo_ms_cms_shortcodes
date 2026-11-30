<script setup>
import { computed } from 'vue'
import ImageSettings from './settings/ImageSettings.vue'

const props = defineProps({ component: { type: Object, required: true } })
const type = computed(() => props.component.component_type)
const classes = computed({
  get: () => props.component.class_list?.join(' ') ?? '',
  set: (value) => { props.component.class_list = value.trim().split(/\s+/).filter(Boolean) },
})
const textLabel = { Heading: 'Заголовок', Text: 'Текст', Button: 'Подпись кнопки', Footer: 'Текст подвала' }
</script>

<template>
  <div>
    <label v-if="textLabel[type]" class="cms-field">{{ textLabel[type] }}
      <textarea v-if="type === 'Text'" v-model="component.extra_data.text" class="form-control" rows="5" />
      <input v-else v-model="component.extra_data.text" class="form-control" />
    </label>
    <label v-if="type === 'Heading'" class="cms-field">Уровень
      <select v-model.number="component.extra_data.level" class="form-select">
        <option v-for="level in 6" :key="level" :value="level">H{{ level }}</option>
      </select>
    </label>
    <label v-if="type === 'Header'" class="cms-field">Название сайта<input v-model="component.extra_data.brand" class="form-control" /></label>
    <ImageSettings v-if="type === 'Image'" :component="component" />
    <template v-if="type === 'Button'">
      <label class="cms-field">Действие<select v-model="component.extra_data.action" class="form-select"><option value="">Без ссылки</option><option value="goToUrl">Открыть ссылку</option></select></label>
      <template v-if="component.extra_data.action === 'goToUrl'">
        <label class="cms-field">Ссылка<input v-model="component.extra_data.href" class="form-control" /></label>
        <label class="cms-field">Открывать<select v-model="component.extra_data.target" class="form-select"><option value="_self">В этой вкладке</option><option value="_blank">В новой вкладке</option></select></label>
      </template>
      <label class="cms-field">Стиль<select v-model="component.extra_data.variant" class="form-select"><option value="primary">Основная</option><option value="secondary">Вторичная</option><option value="outline-primary">Контурная</option></select></label>
    </template>
    <template v-if="type === 'PageCard'">
      <label class="cms-field">Название<input v-model="component.extra_data.title" class="form-control" /></label>
      <label class="cms-field">Описание<textarea v-model="component.extra_data.description" class="form-control" rows="3" /></label>
      <label class="cms-field">Ссылка<input v-model="component.extra_data.path" class="form-control" /></label>
      <label class="cms-field">Адрес изображения<input v-model="component.extra_data.image" class="form-control" /></label>
    </template>
    <template v-if="type === 'Grid'">
      <label class="cms-field">Колонки<select v-model.number="component.extra_data.cols" class="form-select"><option v-for="n in 4" :key="n" :value="n">{{ n }}</option></select></label>
      <label class="form-check mb-3"><input v-model="component.extra_data.show_latest" class="form-check-input" type="checkbox" /> Показывать последние страницы</label>
      <label v-if="component.extra_data.show_latest" class="cms-field">Количество<input v-model.number="component.extra_data.limit" class="form-control" type="number" min="1" max="20" /></label>
    </template>
    <label v-if="type === 'Container'" class="cms-field">Максимальная ширина<input v-model="component.extra_data.max_width" class="form-control" placeholder="Например, 760px" /></label>
    <label v-if="type === 'CategoryMenu'" class="cms-field">Расположение<select v-model="component.extra_data.mode" class="form-select"><option value="h">Горизонтально</option><option value="v">Вертикально</option></select></label>
    <label class="form-check mb-3"><input v-model="component.is_active" class="form-check-input" type="checkbox" /> Показывать блок</label>
    <details>
      <summary class="small mb-2">Оформление блока</summary>
      <label class="cms-field">Классы оформления<input v-model.lazy="classes" class="form-control" placeholder="Например, p-3 rounded" /></label>
    </details>
  </div>
</template>
