from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from .models import CmsShortcodeInstance, CmsShortcodeTemplate


def template_block(template):
    return {
        'uid': f'template-{template.pk}',
        'template': template.pk,
        'template_name': template.name,
        'component_type': template.component_type.name if template.component_type else None,
        'class_list': template.class_list,
        'extra_data': template.extra_data,
        'is_active': template.is_active,
        'icon_name': template.icon_name,
        'allow_children': template.allow_children,
        'children': [],
    }


def page_blocks(page):
    rows = page.instances.select_related('template__component_type').order_by('position', 'pk')
    nodes = {}
    for row in rows:
        nodes[row.pk] = {
            **template_block(row.template),
            'id': row.pk,
            'uid': row.uid,
            'page': row.page_id,
            'parent': row.parent_id,
            'position': row.position,
            'class_list': row.class_list,
            'extra_data': row.extra_data,
            'is_active': row.is_active,
            'icon_name': row.icon_name,
            'allow_children': row.allow_children,
        }
    roots = []
    for node in nodes.values():
        parent = nodes.get(node['parent'])
        if parent is None:
            roots.append(node)
        else:
            parent['children'].append(node)
    return roots


def flatten_blocks(blocks):
    stack = list(reversed(blocks))
    while stack:
        block = stack.pop()
        yield block
        stack.extend(reversed(block['children']))


def ordered_rows(rows):
    by_uid = {row['uid']: row for row in rows}
    if len(by_uid) != len(rows):
        raise ValidationError({'uid': 'Идентификаторы блоков должны быть уникальными.'})

    children = {}
    positions = set()
    for row in rows:
        parent = row.get('parent')
        if parent and parent not in by_uid:
            raise ValidationError({'parent': 'Родитель должен принадлежать этой странице.'})
        slot = (parent, row['position'])
        if slot in positions:
            raise ValidationError({'position': 'Порядок соседних блоков должен быть уникальным.'})
        positions.add(slot)
        children.setdefault(parent, []).append(row)

    ordered = []
    stack = [(row, 1) for row in reversed(children.get(None, []))]
    while stack:
        row, depth = stack.pop()
        if depth > 32:
            raise ValidationError({'parent': 'Допускается до 32 уровней вложенности.'})
        ordered.append(row)
        stack.extend((child, depth + 1) for child in reversed(children.get(row['uid'], [])))
    if len(ordered) != len(rows):
        raise ValidationError({'parent': 'Дерево блоков содержит цикл.'})
    return ordered


def touch_page(page):
    type(page).objects.filter(pk=page.pk).update(last_update=timezone.now())


def replace_blocks(page, rows):
    ordered = ordered_rows(rows)
    template_ids = {row['template'] for row in rows}
    if len(CmsShortcodeTemplate.objects.in_bulk(template_ids)) != len(template_ids):
        raise ValidationError({'template': 'Один из шаблонов не найден.'})
    uids = {row['uid'] for row in rows}
    if CmsShortcodeInstance.objects.filter(uid__in=uids).exclude(page=page).exists():
        raise ValidationError({'uid': 'Один из блоков уже принадлежит другой странице.'})

    try:
        with transaction.atomic():
            page.instances.all().delete()
            saved = {}
            for row in ordered:
                fields = {key: value for key, value in row.items() if key not in ('page', 'parent', 'template')}
                saved[row['uid']] = CmsShortcodeInstance.objects.create(
                    page=page,
                    parent=saved.get(row.get('parent')),
                    template_id=row['template'],
                    **fields,
                )
            touch_page(page)
    except IntegrityError as error:
        raise ValidationError({'detail': 'Блоки конфликтуют с данными другой операции. Повторите сохранение.'}) from error
