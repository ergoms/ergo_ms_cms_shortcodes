from django.db import IntegrityError, transaction
from django.db.models import Max
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404
from rest_framework import generics, serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, SAFE_METHODS
from rest_framework.response import Response
from rest_framework.views import APIView

from .blocks import flatten_blocks, page_blocks, replace_blocks, touch_page
from .media import image_url, renderable_blocks
from .models import CmsPage, CmsShortcodeCategory, CmsShortcodeInstance, CmsShortcodeTemplate, SiteLayout
from .permissions import CanManageShortcodes
from .publishing import layout_blocks, page_data, publish_page, published_pages
from .serializers import (
    BlockInputSerializer, CmsCategorySerializer, InstanceSerializer,
    PageSerializer, SiteLayoutSerializer, TemplateSerializer,
)

EDITOR = (CanManageShortcodes,)
PUBLIC = (AllowAny,)
PAGE_ID = serializers.IntegerField(min_value=1, max_value=9223372036854775807)


def page_id_from(query):
    try:
        return PAGE_ID.run_validation(query.get('page'))
    except serializers.ValidationError as error:
        raise serializers.ValidationError({'page': error.detail}) from error


def limit_from(query, default, maximum):
    try:
        value = serializers.IntegerField(min_value=1).run_validation(query.get('limit', default))
        return min(value, maximum)
    except serializers.ValidationError as error:
        raise serializers.ValidationError({'limit': error.detail}) from error


class PublicReadMixin:
    def get_permissions(self):
        classes = PUBLIC if self.request.method in SAFE_METHODS else EDITOR
        return [permission() for permission in classes]


class ShortcodeCategoryViewSet(viewsets.ModelViewSet):
    permission_classes = EDITOR
    queryset = CmsShortcodeCategory.objects.order_by('name', 'pk')
    serializer_class = CmsCategorySerializer
    pagination_class = None


class TemplateViewSet(viewsets.ModelViewSet):
    permission_classes = EDITOR
    queryset = CmsShortcodeTemplate.objects.select_related('component_type').order_by('name', 'pk')
    serializer_class = TemplateSerializer
    pagination_class = None

    def perform_create(self, serializer):
        serializer.save(creator=self.request.user)

    @action(detail=False, methods=['post'])
    @transaction.atomic
    def defaults(self, request):
        SiteLayout.objects.select_for_update().get_or_create(pk=1)
        defaults = [
            ('Heading', 'Заголовок', {'text': 'Заголовок страницы', 'level': 2}),
            ('Text', 'Текст', {'text': 'Добавьте описание.'}),
            ('Container', 'Контейнер', {}),
            ('Grid', 'Сетка', {'cols': 3, 'limit': 6}),
            ('Image', 'Изображение', {}),
            ('Button', 'Кнопка', {'text': 'Подробнее', 'variant': 'primary'}),
            ('PageCard', 'Карточка страницы', {'title': 'Страница'}),
            ('Header', 'Шапка сайта', {'brand': 'Мой сайт'}),
            ('Footer', 'Подвал сайта', {'text': 'Мой сайт'}),
            ('CategoryMenu', 'Меню сайта', {'mode': 'h'}),
        ]
        for type_name, title, data in defaults:
            category = CmsShortcodeCategory.objects.filter(name=type_name).order_by('pk').first()
            if category is None:
                category = CmsShortcodeCategory.objects.create(name=type_name)
            CmsShortcodeTemplate.objects.get_or_create(
                name=title,
                defaults={
                    'creator': request.user, 'component_type': category, 'extra_data': data,
                    'allow_children': type_name in {'Container', 'Grid', 'Header', 'Footer'},
                },
            )
        return Response(status=status.HTTP_204_NO_CONTENT)

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError as error:
            raise serializers.ValidationError({
                'detail': 'Шаблон используется в блоках страниц. Сначала замените или удалите эти блоки.',
            }) from error


class PageViewSet(PublicReadMixin, viewsets.ModelViewSet):
    queryset = CmsPage.objects.all()
    serializer_class = PageSerializer
    lookup_field = 'slug'

    def get_queryset(self):
        return published_pages() if self.request.method in SAFE_METHODS else super().get_queryset()

    def list(self, request):
        pages = self.get_queryset()
        if name := request.query_params.get('name'):
            pages = pages.filter(published_data__name=name)
        if slug := request.query_params.get('slug'):
            pages = pages.filter(slug=slug)
        if (homepage := request.query_params.get('is_homepage')) in ('true', 'false'):
            pages = pages.filter(published_homepage=homepage == 'true')
        ordering = request.query_params.get('ordering', '-date_of_creation')
        sort_keys = {'name': 'published_data__name', 'date_of_creation': 'date_of_creation'}
        sort = sort_keys.get(ordering.lstrip('-'), 'date_of_creation')
        if ordering.startswith('-'):
            sort = '-' + sort
        pages = pages.order_by(sort, 'pk')
        if request.query_params.get('summary') == '1':
            return Response([
                {'id': pk, 'name': name, 'full_url': f'/shortcodes/{slug or "home"}'}
                for pk, name, slug in pages.values_list('pk', 'published_data__name', 'slug')
            ])
        limit = limit_from(request.query_params, 100, 100)
        return Response([page_data(page) for page in pages[:limit]])

    def retrieve(self, request, *args, **kwargs):
        return Response(page_data(self.get_object()))

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        self.queryset = self.queryset.select_for_update()
        return super().update(request, *args, **kwargs)

    @action(detail=False, methods=['get'])
    def latest(self, request):
        limit = limit_from(request.query_params, 6, 20)
        pages = self.get_queryset().order_by('-date_of_creation', '-pk')[:limit]
        return Response([page_data(page, card=True) for page in pages])


class PageByFullPathView(APIView):
    permission_classes = PUBLIC

    def get(self, request):
        path = (request.query_params.get('full_path') or '').strip('/')
        slug = path.rsplit('/', 1)[-1]
        pages = published_pages()
        lookup = {'published_homepage': True} if path in ('', 'home') else {'slug': slug}
        page = get_object_or_404(pages, **lookup)
        return Response(page_data(page))


class DraftListView(generics.ListAPIView):
    permission_classes = EDITOR
    queryset = CmsPage.objects.order_by('-last_update', 'pk')
    serializer_class = PageSerializer
    pagination_class = None

    def get_serializer_context(self):
        return {**super().get_serializer_context(), 'summary': True}


class DraftDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = EDITOR
    queryset = CmsPage.objects.all()
    serializer_class = PageSerializer

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        self.queryset = self.queryset.select_for_update()
        page = self.get_object()
        serializer = self.get_serializer(page, data=request.data, partial=kwargs.get('partial', False))
        serializer.is_valid(raise_exception=True)
        if 'blocks' in request.data:
            blocks = BlockInputSerializer(data=request.data['blocks'], many=True, max_length=2000)
            blocks.is_valid(raise_exception=True)
            if any(row.get('page', page.pk) != page.pk for row in blocks.validated_data):
                raise serializers.ValidationError({'page': 'Все блоки должны относиться к одной странице.'})
            replace_blocks(page, blocks.validated_data)
        serializer.save()
        return Response(serializer.data)


class PublicationView(APIView):
    permission_classes = EDITOR

    def post(self, request, pk):
        return Response(PageSerializer(publish_page(pk)).data)

    @transaction.atomic
    def delete(self, request, pk):
        page = get_object_or_404(CmsPage.objects.select_for_update(), pk=pk)
        page.published_data = None
        page.published_homepage = False
        page.save(update_fields=['published_data', 'published_homepage'])
        return Response(PageSerializer(page).data)


class ImagePreviewView(APIView):
    permission_classes = EDITOR

    def get(self, request):
        url = image_url(request.query_params.get('path'))
        if url is None:
            raise serializers.ValidationError({'path': 'Выберите изображение из хранилища конструктора.'})
        return Response({'url': url})


class InstanceViewSet(PublicReadMixin, viewsets.ModelViewSet):
    queryset = CmsShortcodeInstance.objects.all()
    serializer_class = InstanceSerializer

    def list(self, request):
        if request.query_params.get('page') is not None:
            pages = [get_object_or_404(published_pages(), pk=page_id_from(request.query_params))]
        else:
            pages = published_pages().order_by('pk')
        return Response([
            node for page in pages
            for node in flatten_blocks(renderable_blocks(page.published_data['blocks']))
        ])

    def retrieve(self, request, pk=None):
        try:
            instance_id = PAGE_ID.run_validation(pk)
        except serializers.ValidationError:
            return Response(status=status.HTTP_404_NOT_FOUND)
        for page in published_pages().iterator():
            for node in flatten_blocks(page.published_data['blocks']):
                if node['id'] == instance_id:
                    return Response(renderable_blocks([node])[0])
        return Response(status=status.HTTP_404_NOT_FOUND)

    @action(detail=False, methods=['get'])
    def tree(self, request):
        page = get_object_or_404(published_pages(), pk=page_id_from(request.query_params))
        return Response(renderable_blocks(page.published_data['blocks']))

    @action(detail=False, methods=['post'], url_path='bulk_create')
    @transaction.atomic
    def bulk_create(self, request):
        validator = BlockInputSerializer(data=request.data, many=True, max_length=2000)
        validator.is_valid(raise_exception=True)
        rows = validator.validated_data
        page_id = request.query_params.get('page') or (rows[0].get('page') if rows else None)
        page = get_object_or_404(CmsPage.objects.select_for_update(), pk=page_id_from({'page': page_id}))
        if any(row.get('page', page.pk) != page.pk for row in rows):
            raise serializers.ValidationError({'page': 'Все блоки должны относиться к одной странице.'})
        replace_blocks(page, rows)
        return Response(list(flatten_blocks(renderable_blocks(page_blocks(page)))), status=status.HTTP_201_CREATED)

    def _save_instance(self, serializer, page):
        parent = serializer.validated_data.get('parent')
        if serializer.instance and 'parent' not in serializer.validated_data:
            parent = serializer.instance.parent
        if 'position' in serializer.validated_data:
            position = serializer.validated_data['position']
        elif serializer.instance is not None:
            position = serializer.instance.position
        else:
            maximum = page.instances.filter(parent=parent).aggregate(value=Max('position'))['value']
            position = 0 if maximum is None else maximum + 1
        matches = page.instances.filter(parent=parent, position=position)
        if serializer.instance:
            matches = matches.exclude(pk=serializer.instance.pk)
        if matches.exists():
            raise serializers.ValidationError({'position': 'Это место уже занято.'})
        try:
            serializer.save(position=position)
        except IntegrityError as error:
            raise serializers.ValidationError({'detail': 'Блок конфликтует с сохранёнными данными.'}) from error
        touch_page(page)

    @transaction.atomic
    def perform_create(self, serializer):
        page = get_object_or_404(CmsPage.objects.select_for_update(), pk=serializer.validated_data['page'].pk)
        self._save_instance(serializer, page)

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        page_id = self.get_object().page_id
        get_object_or_404(CmsPage.objects.select_for_update(), pk=page_id)
        return super().update(request, *args, **kwargs)

    def perform_update(self, serializer):
        self._save_instance(serializer, serializer.instance.page)

    @transaction.atomic
    def perform_destroy(self, instance):
        page = get_object_or_404(CmsPage.objects.select_for_update(), pk=instance.page_id)
        get_object_or_404(page.instances, pk=instance.pk).delete()
        touch_page(page)


class SiteLayoutView(PublicReadMixin, APIView):
    def get(self, request, pk=1):
        if pk != 1:
            return Response(status=status.HTTP_404_NOT_FOUND)
        layout = SiteLayout.objects.filter(pk=1).first() or SiteLayout(pk=1)
        page_ids = layout.menu_pages.filter(published_data__isnull=False).order_by('pk').values_list('pk', flat=True) if not layout._state.adding else []
        return Response({
            'id': 1, 'header_template': layout.header_template_id, 'footer_template': layout.footer_template_id,
            'menu_pages': list(page_ids), 'blocks': renderable_blocks(layout.applied_blocks),
        })

    @transaction.atomic
    def patch(self, request, pk=1):
        if pk != 1:
            return Response(status=status.HTTP_404_NOT_FOUND)
        layout, _ = SiteLayout.objects.select_for_update().get_or_create(pk=1)
        serializer = SiteLayoutSerializer(layout, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        layout = serializer.save()
        layout.applied_blocks = layout_blocks(layout)
        layout.save(update_fields=['applied_blocks'])
        return Response(serializer.data)

    put = patch

    def post(self, request):
        return self.patch(request)


class LayoutEditorView(SiteLayoutView):
    def get_permissions(self):
        return [CanManageShortcodes()]

    def get(self, request):
        layout, _ = SiteLayout.objects.get_or_create(pk=1)
        return Response(SiteLayoutSerializer(layout).data)
