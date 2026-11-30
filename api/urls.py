from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    DraftDetailView, DraftListView, ImagePreviewView, InstanceViewSet, LayoutEditorView, PageByFullPathView,
    PageViewSet, PublicationView, ShortcodeCategoryViewSet, SiteLayoutView, TemplateViewSet,
)

router = DefaultRouter()
router.register('templates', TemplateViewSet, basename='shortcode-template')
router.register('pages', PageViewSet, basename='shortcode-page')
router.register('instances', InstanceViewSet, basename='shortcode-instance')
router.register('categories', ShortcodeCategoryViewSet, basename='shortcode-category')

urlpatterns = [
    path('pages/by_path/', PageByFullPathView.as_view(), name='shortcode-page-by-full-path'),
    path('layout/', SiteLayoutView.as_view(), name='shortcode-site-layout'),
    path('layout/<int:pk>/', SiteLayoutView.as_view(), name='shortcode-site-layout-detail'),
    path('editor/layout/', LayoutEditorView.as_view(), name='shortcode-editor-layout'),
    path('editor/image/', ImagePreviewView.as_view(), name='shortcode-editor-image'),
    path('editor/pages/', DraftListView.as_view(), name='shortcode-draft-list'),
    path('editor/pages/<int:pk>/', DraftDetailView.as_view(), name='shortcode-draft-detail'),
    path('editor/pages/<int:pk>/publication/', PublicationView.as_view(), name='shortcode-publication'),
    path('', include(router.urls)),
]
