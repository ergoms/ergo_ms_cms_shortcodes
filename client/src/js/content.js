import DOMPurify from 'dompurify'

export function safeUrl(input, { image = false } = {}) {
  if (typeof input !== 'string') return ''
  const value = input.trim()
  if (!value || /[\\\u0000-\u001f\u007f]/.test(value) || value.startsWith('//')) return ''
  if (!image && value.startsWith('#')) return value
  try {
    const parsed = new URL(value, 'https://cms.invalid')
    if (['http:', 'https:'].includes(parsed.protocol)) return value
    if (!image && ['mailto:', 'tel:'].includes(parsed.protocol)) return value
  } catch {
    return ''
  }
  return ''
}

export function safeHtml(html) {
  return DOMPurify.sanitize(html, {
    ALLOWED_TAGS: ['a', 'b', 'blockquote', 'br', 'code', 'em', 'i', 'li', 'ol', 'p', 'pre', 's', 'strong', 'u', 'ul'],
    ALLOWED_ATTR: ['href', 'title'],
    ALLOW_UNKNOWN_PROTOCOLS: false,
    ALLOW_DATA_ATTR: false,
  })
}
