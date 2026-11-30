import { apiClient } from '@/js/api/manager.js'
import { mediaApiClient } from '@/js/api/media-api-client.js'
import { buildMediaUploadOptions } from '@/js/mediaUploadLimits.js'
import { endpoints } from '../../js/endpoints.js'

const ep = endpoints.shortcodes
const detail = (base, id) => base + encodeURIComponent(id) + '/'
const list = (data) => Array.isArray(data) ? data : data?.results ?? []
const get = (url, params = {}) => apiClient.get(url, params).then((response) => response.data)
const publicGet = (url, params = {}) => apiClient.get(url, params, false, { quietStatuses: [404] })
const publication = (id) => detail(ep.drafts, id) + 'publication/'

export const shortcodesService = {
  drafts: () => get(ep.drafts).then(list),
  draft: (id) => get(detail(ep.drafts, id)),
  createPage: async (data) => (await apiClient.post(ep.pages, data)).data,
  updatePage: async (id, data) => (await apiClient.patch(detail(ep.drafts, id), data)).data,
  deletePage: (id) => apiClient.delete(detail(ep.drafts, id)),
  publish: async (id) => (await apiClient.post(publication(id))).data,
  unpublish: async (id) => (await apiClient.delete(publication(id))).data,
  templates: () => get(ep.templates).then(list),
  template: (id) => get(detail(ep.templates, id)),
  installTemplates: () => apiClient.post(ep.templates + 'defaults/'),
  saveTemplate: (id, data) => id
    ? apiClient.patch(detail(ep.templates, id), data)
    : apiClient.post(ep.templates, data),
  deleteTemplate: (id) => apiClient.delete(detail(ep.templates, id)),
  categories: () => get(ep.categories).then(list),
  layoutEditor: () => get(ep.layoutEditor),
  applyLayout: (data) => apiClient.patch(ep.layoutEditor, data),
  publicLayout: async () => (await publicGet(ep.layout)).data,
  publicPage: (path) => publicGet(ep.pageByPath, { full_path: path }),
  publicPages: async () => list((await publicGet(ep.pages, { summary: 1 })).data),
  latestPages: async (limit) => list((await publicGet(ep.latest, { limit })).data),
  async uploadImage(file) {
    const upload = await mediaApiClient.upload(file, buildMediaUploadOptions({
      targetDir: 'cms_shortcodes/images',
      allowedTypes: ['png', 'jpg', 'jpeg', 'webp', 'gif'],
      maxSize: 10 * 1024 * 1024,
    }))
    const preview = await get(ep.imagePreview, { path: upload.path })
    return { path: upload.path, url: preview.url }
  },
}

export function errorMessage(error) {
  const data = error?.response?.data
  if (typeof data?.detail === 'string') return data.detail
  const message = Object.values(data ?? {}).flat().find((value) => typeof value === 'string')
  return message || 'Не удалось выполнить действие. Повторите попытку.'
}
