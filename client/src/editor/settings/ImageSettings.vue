<script setup>
import { computed, ref } from 'vue'
import { safeUrl } from '../../js/content.js'
import { errorMessage, shortcodesService } from '../../js/shortcodesService.js'

const props = defineProps({ component: { type: Object, required: true } })
const error = ref('')
const loading = ref(false)
const src = computed(() => safeUrl(props.component.extra_data.src, { image: true }))

async function upload(event) {
  const file = event.target.files?.[0]
  if (!file) return
  loading.value = true
  error.value = ''
  try {
    const image = await shortcodesService.uploadImage(file)
    props.component.extra_data.media_path = image.path
    props.component.extra_data.src = image.url
  } catch (cause) {
    error.value = errorMessage(cause)
  } finally {
    loading.value = false
    event.target.value = ''
  }
}

function setAddress(event) {
  delete props.component.extra_data.media_path
  props.component.extra_data.src = event.target.value.trim()
}
</script>

<template>
  <div>
    <img v-if="src" :src="src" :alt="component.extra_data.alt || ''" class="cms-image-preview mb-3" />
    <label class="cms-field">Адрес изображения
      <input :value="component.extra_data.media_path ? '' : component.extra_data.src" class="form-control"
        :placeholder="component.extra_data.media_path ? 'Загружено в хранилище' : ''" @input="setAddress" />
    </label>
    <label class="cms-field">Файл изображения
      <input class="form-control form-control-sm" type="file" accept="image/png,image/jpeg,image/webp,image/gif"
        :disabled="loading" @change="upload" />
    </label>
    <p v-if="loading" role="status">Загрузка…</p>
    <p v-if="error" class="text-danger small" role="alert">{{ error }}</p>
    <label class="cms-field">Описание для экранных читалок<input v-model="component.extra_data.alt" class="form-control" /></label>
    <label class="cms-field">Ширина<input v-model.trim="component.extra_data.width" class="form-control" placeholder="В пикселях или процентах" /></label>
    <label class="cms-field">Высота<input v-model.trim="component.extra_data.height" class="form-control" placeholder="В пикселях или процентах" /></label>
  </div>
</template>

<style scoped>
.cms-image-preview { display: block; max-width: 100%; max-height: 160px; border-radius: 8px; }
</style>
