from django.db import migrations, models
from django.utils import timezone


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


def preserve_publications(apps, schema_editor):
    database = schema_editor.connection.alias
    pages = apps.get_model('cms_shortcodes', 'CmsPage').objects.using(database)
    layouts = apps.get_model('cms_shortcodes', 'SiteLayout').objects.using(database)
    homepage = pages.filter(is_homepage=True).order_by('pk').values_list('pk', flat=True).first()
    now = timezone.now()
    for page in pages.order_by('pk').iterator(chunk_size=100):
        nodes = {}
        preview = None
        for row in page.instances.select_related('template__component_type').order_by('position', 'pk'):
            block = {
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
            nodes[row.pk] = block
            if preview is None and block['component_type'] == 'Image' and isinstance(row.extra_data, dict):
                preview = row.extra_data.get('src')

        roots = []
        for block in nodes.values():
            parent = nodes.get(block['parent'])
            if parent is None:
                roots.append(block)
            else:
                parent['children'].append(block)
        pages.filter(pk=page.pk).update(
            published_data={'name': page.name, 'blocks': roots, 'preview_image': preview},
            published_at=max(now, page.last_update),
            published_homepage=page.pk == homepage,
        )

    for layout in layouts.select_related('header_template__component_type', 'footer_template__component_type'):
        blocks = [
            {**template_block(template), 'placement': placement}
            for placement, template in (
                ('header', layout.header_template), ('footer', layout.footer_template),
            )
            if template is not None
        ]
        layouts.filter(pk=layout.pk).update(applied_blocks=blocks)


class Migration(migrations.Migration):
    dependencies = [('cms_shortcodes', '0001_initial')]
    operations = [
        migrations.AddField(
            model_name='cmspage', name='published_data', field=models.JSONField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='cmspage', name='published_at', field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='cmspage', name='published_homepage', field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name='sitelayout', name='applied_blocks', field=models.JSONField(blank=True, default=list),
        ),
        migrations.RunPython(preserve_publications, migrations.RunPython.noop),
        migrations.AddConstraint(
            model_name='cmspage',
            constraint=models.UniqueConstraint(
                fields=('published_homepage',),
                condition=models.Q(published_homepage=True),
                name='cms_shortcodes_one_public_homepage',
            ),
        ),
    ]
