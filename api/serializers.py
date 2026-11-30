from rest_framework import serializers
from rest_framework.validators import UniqueValidator

from .blocks import page_blocks
from .media import renderable_blocks, validate_extra_data, with_image_url
from .models import CmsPage, CmsShortcodeCategory, CmsShortcodeInstance, CmsShortcodeTemplate, SiteLayout

RESERVED_SLUGS = {'home', 'editor', 'pages', 'templates', 'site-layouts', 'create-page', 'shortcode-editor'}


class CmsCategorySerializer(serializers.ModelSerializer):
    name = serializers.CharField(max_length=100, validators=[
        UniqueValidator(queryset=CmsShortcodeCategory.objects.all()),
    ])

    class Meta:
        model = CmsShortcodeCategory
        fields = ['id', 'name']


class ComponentTypeField(serializers.SlugRelatedField):
    def to_internal_value(self, value):
        category = self.get_queryset().filter(name=value).order_by('pk').first()
        if category is None:
            self.fail('does_not_exist', slug_name='name', value=value)
        return category


class TemplateSerializer(serializers.ModelSerializer):
    component_type = ComponentTypeField(
        queryset=CmsShortcodeCategory.objects.all(), slug_field='name', allow_null=True,
    )
    class_list = serializers.ListField(child=serializers.CharField(), required=False)
    extra_data = serializers.DictField(required=False)
    validate_extra_data = staticmethod(validate_extra_data)

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['extra_data'] = with_image_url(data['extra_data'])
        return data

    class Meta:
        model = CmsShortcodeTemplate
        fields = [
            'id', 'name', 'component_type', 'class_list', 'extra_data',
            'is_active', 'icon_name', 'allow_children',
        ]


class BlockInputSerializer(serializers.Serializer):
    page = serializers.IntegerField(min_value=1, required=False)
    template = serializers.IntegerField(min_value=1)
    uid = serializers.CharField(max_length=64)
    parent = serializers.CharField(max_length=64, allow_null=True, default=None)
    position = serializers.IntegerField(min_value=0, max_value=2147483647, default=0)
    class_list = serializers.ListField(child=serializers.CharField(), required=False)
    extra_data = serializers.DictField(required=False)
    validate_extra_data = staticmethod(validate_extra_data)
    is_active = serializers.BooleanField(required=False)
    icon_name = serializers.CharField(max_length=100, allow_null=True, allow_blank=True, required=False)
    allow_children = serializers.BooleanField(required=False)


class InstanceSerializer(serializers.ModelSerializer):
    class_list = serializers.ListField(child=serializers.CharField(), required=False)
    extra_data = serializers.DictField(required=False)
    validate_extra_data = staticmethod(validate_extra_data)

    class Meta:
        model = CmsShortcodeInstance
        fields = [
            'id', 'template', 'page', 'parent', 'class_list', 'extra_data',
            'position', 'uid', 'allow_children', 'icon_name', 'is_active',
        ]
        # Validate the effective position under the page lock.
        validators = []

    def validate(self, attrs):
        instance = self.instance
        page = attrs.get('page', instance.page if instance else None)
        parent = attrs.get('parent', instance.parent if instance else None)
        if instance and instance.page_id != page.pk:
            raise serializers.ValidationError({'page': 'Блок нельзя перенести на другую страницу.'})
        seen = {instance.pk} if instance else set()
        cursor = parent
        while cursor is not None:
            if cursor.pk in seen or cursor.page_id != page.pk or len(seen) >= 32:
                raise serializers.ValidationError({'parent': 'Некорректная вложенность блоков.'})
            seen.add(cursor.pk)
            cursor = cursor.parent
        return attrs


class SiteLayoutSerializer(serializers.ModelSerializer):
    menu_pages = serializers.PrimaryKeyRelatedField(queryset=CmsPage.objects.all(), many=True, required=False)

    class Meta:
        model = SiteLayout
        fields = ['id', 'header_template', 'footer_template', 'menu_pages']


class PageSerializer(serializers.ModelSerializer):
    slug = serializers.SlugField(required=False, allow_null=True, allow_blank=True)
    creator = serializers.HiddenField(default=serializers.CreateOnlyDefault(serializers.CurrentUserDefault()))
    full_url = serializers.ReadOnlyField()
    published = serializers.SerializerMethodField()
    has_unpublished_changes = serializers.SerializerMethodField()
    instances = serializers.SerializerMethodField()

    class Meta:
        model = CmsPage
        fields = [
            'id', 'name', 'slug', 'is_homepage', 'full_url', 'creator', 'instances',
            'published', 'published_at', 'has_unpublished_changes',
        ]
        read_only_fields = ['published_at']

    def get_published(self, page):
        return page.published_data is not None

    def get_has_unpublished_changes(self, page):
        return page.published_at is not None and page.last_update > page.published_at

    def get_instances(self, page):
        return [] if self.context.get('summary') else renderable_blocks(page_blocks(page))

    def validate(self, attrs):
        page = self.instance
        slug = (attrs.get('slug', page.slug if page else None) or '').strip().lower()
        if page and page.published_at and page.slug and slug != page.slug.lower():
            raise serializers.ValidationError({'slug': 'Адрес закреплён после первой публикации.'})
        if 'slug' in attrs or page is None:
            if page and page.slug and slug == page.slug.lower():
                slug = page.slug
            elif slug in RESERVED_SLUGS:
                raise serializers.ValidationError({'slug': 'Этот адрес зарезервирован.'})
            attrs['slug'] = slug or None
        homepage = attrs.get('is_homepage', page.is_homepage if page else False)
        existing_public_home = page and page.published_at and not page.slug
        if not slug and not (homepage or existing_public_home):
            raise serializers.ValidationError({'slug': 'Укажите адрес страницы.'})
        if slug and CmsPage.objects.filter(slug__iexact=slug).exclude(pk=page.pk if page else None).exists():
            raise serializers.ValidationError({'slug': 'Этот адрес уже используется.'})
        return attrs
