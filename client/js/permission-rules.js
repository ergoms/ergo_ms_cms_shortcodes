export default [{
  match: (route) => route.meta?.shortcodesEditor === true,
  module: 'cms_shortcodes',
  permissions: ['manage'],
  title: 'Нет доступа к конструктору',
  message: 'Для управления страницами требуется право конструктора сайта.',
}]
