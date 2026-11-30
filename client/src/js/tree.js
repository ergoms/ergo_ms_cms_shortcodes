export function findBlock(nodes, uid) {
  for (const node of nodes) {
    if (node.uid === uid) return node
    const match = findBlock(node.children ?? [], uid)
    if (match) return match
  }
  return null
}

export function makeBlock(template, children = []) {
  return {
    uid: crypto.randomUUID(),
    template: template.template ?? template.id,
    template_name: template.template_name ?? template.name,
    component_type: template.component_type,
    class_list: [...(template.class_list ?? [])],
    extra_data: JSON.parse(JSON.stringify(template.extra_data ?? {})),
    icon_name: template.icon_name,
    is_active: template.is_active ?? true,
    allow_children: template.allow_children ?? false,
    children,
  }
}

export function copyBlocks(nodes) {
  return nodes.map((node) => makeBlock(node, copyBlocks(node.children ?? [])))
}

export function toRows(nodes, page, parent = null) {
  return nodes.flatMap((node, position) => [
    {
      uid: node.uid,
      page,
      parent,
      position,
      template: node.template,
      class_list: node.class_list,
      extra_data: node.extra_data,
      icon_name: node.icon_name ?? null,
      is_active: node.is_active,
      allow_children: node.allow_children,
    },
    ...toRows(node.children ?? [], page, node.uid),
  ])
}

export function pageStatus(page) {
  if (!page.published) return { label: 'Черновик', tone: 'draft' }
  if (page.has_unpublished_changes) return { label: 'Есть правки', tone: 'pending' }
  return { label: 'Опубликовано', tone: 'published' }
}
