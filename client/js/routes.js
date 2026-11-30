const editor = (title) => ({ title, requiresAuth: true, shortcodesEditor: true })
const pages = () => import('../src/AllPages.vue')
const edit = () => import('../src/editor/ShortcodeEditor.vue')

export default {
  Shortcodes: {
    path: '/shortcodes',
    component: pages,
    redirect: 'MainShortcodePage',
    meta: editor('Конструктор сайта'),
  },
  MainShortcodePage: {
    path: '/shortcodes/editor',
    component: pages,
    meta: editor('Страницы сайта'),
  },
  Pages: {
    path: '/shortcodes/pages',
    component: pages,
    redirect: 'MainShortcodePage',
    meta: editor('Страницы сайта'),
  },
  ShortcodeEditor: {
    path: '/shortcodes/editor/:id',
    component: edit,
    meta: editor('Редактор страницы'),
  },
  ShortcodesLegacyEditor: {
    path: '/shortcodes/shortcode-editor',
    component: edit,
    meta: editor('Редактор страницы'),
  },
  CreatePage: {
    path: '/shortcodes/create-page',
    component: () => import('../src/editor/CreatePage.vue'),
    meta: editor('Новая страница'),
  },
  Templates: {
    path: '/shortcodes/templates',
    component: () => import('../src/editor/TemplateManager.vue'),
    meta: editor('Шаблоны блоков'),
  },
  TemplateEditor: {
    path: '/shortcodes/templates/:id',
    component: () => import('../src/editor/TemplateEditor.vue'),
    meta: editor('Редактор шаблона'),
  },
  Layouts: {
    path: '/shortcodes/site-layouts',
    component: () => import('../src/SiteLayout.vue'),
    meta: editor('Разметка сайта'),
  },
  CmsAnyDepthPage: {
    path: '/shortcodes/:parts(.*)+',
    component: () => import('../src/CmsPage.vue'),
    meta: { title: 'Страница сайта', public: true },
  },
}
