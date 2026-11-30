import re

from rest_framework.exceptions import ValidationError

from src.core.utils.media_signing import get_signed_media_url

IMAGE_PATH = re.compile(r'cms_shortcodes/images/[a-zA-Z0-9_-]+\.(?:png|jpe?g|webp|gif)', re.IGNORECASE)


def valid_image_path(value):
    return isinstance(value, str) and IMAGE_PATH.fullmatch(value) is not None


def validate_extra_data(data):
    if 'media_path' in data:
        if not valid_image_path(data['media_path']):
            raise ValidationError({'media_path': 'Выберите изображение из хранилища конструктора.'})
        return {key: value for key, value in data.items() if key != 'src'}
    return data


def image_url(path):
    if valid_image_path(path):
        return get_signed_media_url(path)
    return None


def with_image_url(data):
    if isinstance(data, dict) and (url := image_url(data.get('media_path'))):
        return {**data, 'src': url}
    return data


def renderable_blocks(nodes):
    return [
        {
            **node,
            'extra_data': with_image_url(node['extra_data']),
            'children': renderable_blocks(node['children']),
        }
        for node in nodes
    ]
