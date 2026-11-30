from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from .blocks import flatten_blocks, page_blocks, template_block
from .media import renderable_blocks, with_image_url
from .models import CmsPage, SiteLayout


def published_pages():
    return CmsPage.objects.filter(published_data__isnull=False)


def page_data(page, *, card=False):
    data = page.published_data
    result = {'id': page.pk, 'name': data['name'], 'full_url': page.full_url}
    if card:
        preview = data.get('preview_data') or {'src': data.get('preview_image')}
        return {**result, 'preview_image': with_image_url(preview).get('src')}
    return {
        **result,
        'slug': page.slug,
        'is_homepage': page.published_homepage,
        'instances': renderable_blocks(data['blocks']),
    }


def publish_page(page_id):
    with transaction.atomic():
        # Serialize assignment even when there is currently no homepage.
        SiteLayout.objects.get_or_create(pk=1)
        SiteLayout.objects.select_for_update().get(pk=1)
        page = get_object_or_404(CmsPage.objects.select_for_update(), pk=page_id)
        if not page.slug and not page.is_homepage:
            raise ValidationError({'slug': 'Странице без адреса можно назначить только главную.'})
        blocks = page_blocks(page)
        preview = next(
            (block['extra_data'] for block in flatten_blocks(blocks)
             if block['component_type'] == 'Image' and block['is_active']
             and isinstance(block['extra_data'], dict)
             and (block['extra_data'].get('src') or block['extra_data'].get('media_path'))),
            None,
        )
        if page.is_homepage:
            previous_home = CmsPage.objects.filter(published_homepage=True).exclude(pk=page.pk)
            previous_home.update(published_homepage=False, is_homepage=False)
        page.published_data = {'name': page.name, 'blocks': blocks, 'preview_data': preview}
        page.published_homepage = page.is_homepage
        page.published_at = timezone.now()
        page.save(update_fields=['published_data', 'published_homepage', 'published_at'])
        return page


def layout_blocks(layout):
    return [
        {**template_block(template), 'placement': placement}
        for placement, template in (
            ('header', layout.header_template), ('footer', layout.footer_template),
        )
        if template is not None
    ]
