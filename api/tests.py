from django.contrib.auth import get_user_model
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase
from django.urls import reverse
from rest_framework.test import APITestCase

from src.core.cms.adp.models import ModulePermission, Policy, Role, RoleGroup, UserRole

from .models import CmsPage, CmsShortcodeCategory, CmsShortcodeInstance, CmsShortcodeTemplate


class PublicationTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        users = get_user_model().objects
        cls.admin = users.create_superuser(username='cms-admin', email='admin@example.test', password='unused')
        cls.viewer = users.create_user(username='cms-viewer', email='viewer@example.test')
        cls.editor = users.create_user(username='cms-editor', email='editor@example.test')
        cls.category = CmsShortcodeCategory.objects.create(name='Text')
        cls.template = CmsShortcodeTemplate.objects.create(name='Текст', creator=cls.admin, component_type=cls.category)

    def create_page(self, slug='example', homepage=False):
        return CmsPage.objects.create(name=slug, slug=slug, creator=self.admin, is_homepage=homepage)

    def publish(self, page):
        return self.client.post(reverse('shortcode-publication', args=[page.pk]))

    def by_path(self, path):
        return self.client.get(reverse('shortcode-page-by-full-path'), {'full_path': path})

    def row(self, uid, **fields):
        return {'uid': uid, 'template': self.template.pk, **fields}

    def test_draft_blocks_are_private_and_republish_replaces_snapshot(self):
        page = self.create_page()
        detail = reverse('shortcode-draft-detail', args=[page.pk])
        self.client.force_authenticate(self.admin)
        result = self.client.patch(detail, {'blocks': [self.row('a', extra_data={'text': 'Первая версия'})]}, format='json')
        self.assertEqual(result.status_code, 200, result.data)
        self.assertEqual(self.by_path('example').status_code, 404)
        self.assertEqual(self.publish(page).status_code, 200)
        result = self.client.patch(detail, {'name': 'Новый заголовок', 'blocks': [
            self.row('a', extra_data={'text': 'Вторая версия'}),
        ]}, format='json')
        self.assertEqual(result.status_code, 200, result.data)
        self.assertTrue(result.data['has_unpublished_changes'])
        self.client.force_authenticate(None)
        public = self.by_path('example').data
        self.assertEqual(public['name'], 'example')
        self.assertEqual(public['instances'][0]['extra_data']['text'], 'Первая версия')
        self.assertIn(self.client.get(detail).status_code, (401, 403))
        self.client.force_authenticate(self.admin)
        self.assertEqual(self.publish(page).status_code, 200)
        self.assertEqual(self.by_path('example').data['name'], 'Новый заголовок')
        self.assertEqual(self.client.delete(reverse('shortcode-publication', args=[page.pk])).status_code, 200)
        self.assertEqual(self.by_path('example').status_code, 404)
        self.assertEqual(self.client.patch(detail, {'slug': 'another'}, format='json').status_code, 400)

    def test_only_administrator_or_delegated_editor_can_manage(self):
        page = self.create_page()
        url = reverse('shortcode-draft-detail', args=[page.pk])
        self.client.force_authenticate(self.viewer)
        self.assertEqual(self.client.get(url).status_code, 403)
        self.assertEqual(self.publish(page).status_code, 403)
        role = Role.objects.create(name='Контент')
        group = RoleGroup.objects.create(name='Редакторы страниц', parent_role=role)
        UserRole.objects.filter(user=self.editor).update(is_active=False)
        assignment, _ = UserRole.objects.get_or_create(user=self.editor, role=role)
        assignment.role_groups.add(group)
        ModulePermission.objects.create(
            module_name='cms_shortcodes', permission_key='manage', permission_name='Редактор',
            role_group=group, is_granted=True,
        )
        Policy.objects.create(
            name='API конструктора', resource_path='/api/cms_shortcodes/**',
            policy_type='api', action='allow', is_pattern=True, role_group=group,
        )
        self.client.force_authenticate(self.editor)
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(self.publish(page).status_code, 200)
        self.client.force_authenticate(self.admin)
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(self.publish(page).status_code, 200)
        self.client.force_authenticate(None)
        self.assertEqual(self.by_path(page.slug).status_code, 200)
        self.assertIn(self.client.get(reverse('shortcode-template-list')).status_code, (401, 403))

    def test_invalid_tree_does_not_replace_metadata_or_blocks(self):
        page = self.create_page()
        previous = CmsShortcodeInstance.objects.create(page=page, template=self.template, uid='original')
        url = reverse('shortcode-draft-detail', args=[page.pk])
        self.client.force_authenticate(self.admin)
        result = self.client.patch(url, {'name': 'Переименование', 'blocks': [
            self.row('a', parent='b'), self.row('b', parent='a'),
        ]}, format='json')
        self.assertEqual(result.status_code, 400, result.data)
        page.refresh_from_db()
        self.assertEqual(page.name, 'example')
        self.assertEqual(list(page.instances.values_list('pk', flat=True)), [previous.pk])
        result = self.client.patch(url, {'blocks': []}, format='json')
        self.assertEqual(result.status_code, 200, result.data)
        self.assertFalse(page.instances.exists())

    def test_old_bulk_route_validates_every_row_and_accepts_empty_tree(self):
        page = self.create_page()
        other = self.create_page('other')
        self.client.force_authenticate(self.admin)
        endpoint = reverse('shortcode-instance-bulk-create')
        rows = [self.row('root', page=page.pk), self.row('nested', page=page.pk, parent='root')]
        self.assertEqual(self.client.post(endpoint, rows, format='json').status_code, 201)
        self.assertEqual(page.instances.get(uid='nested').parent.uid, 'root')
        result = self.client.post(endpoint, [self.row('new', page=page.pk), self.row('wrong', page=other.pk)], format='json')
        self.assertEqual(result.status_code, 400)
        self.assertEqual(page.instances.count(), 2)
        self.assertEqual(self.client.post(endpoint + f'?page={page.pk}', [], format='json').status_code, 201)
        self.assertEqual(page.instances.count(), 0)

    def test_homepage_moves_only_when_next_homepage_is_published(self):
        first = self.create_page('first', homepage=True)
        second = self.create_page('second', homepage=True)
        self.client.force_authenticate(self.admin)
        self.assertEqual(self.publish(first).status_code, 200)
        self.assertEqual(self.by_path('home').data['id'], first.pk)
        self.assertEqual(self.publish(second).status_code, 200)
        self.assertEqual(self.by_path('home').data['id'], second.pk)
        self.assertEqual(self.by_path('first').data['id'], first.pk)

    def test_public_catalog_summary_contains_published_metadata_only(self):
        page = self.create_page()
        self.create_page('draft')
        self.client.force_authenticate(self.admin)
        self.assertEqual(self.publish(page).status_code, 200)
        draft_url = reverse('shortcode-draft-detail', args=[page.pk])
        self.assertEqual(self.client.patch(draft_url, {'name': 'Частное название'}).status_code, 200)
        self.client.force_authenticate(None)
        result = self.client.get(reverse('shortcode-page-list'), {'summary': '1'})
        self.assertEqual(result.data, [
            {'id': page.pk, 'name': 'example', 'full_url': '/shortcodes/example'},
        ])

    def test_uploaded_image_uses_scoped_media_path_and_fresh_public_url(self):
        page = self.create_page()
        detail = reverse('shortcode-draft-detail', args=[page.pk])
        preview = reverse('shortcode-editor-image')
        image = 'cms_shortcodes/images/example.png'
        self.client.force_authenticate(self.admin)
        self.assertEqual(self.client.get(preview, {'path': 'avatars/example.png'}).status_code, 400)
        result = self.client.patch(detail, {'blocks': [
            self.row('image', extra_data={'media_path': image, 'src': '/stale'}),
        ]}, format='json')
        self.assertEqual(result.status_code, 200, result.data)
        self.assertEqual(page.instances.get().extra_data, {'media_path': image})
        self.assertIn('/serve/' + image, result.data['instances'][0]['extra_data']['src'])
        self.assertEqual(self.publish(page).status_code, 200)
        self.client.force_authenticate(None)
        self.assertIn(self.client.get(preview, {'path': image}).status_code, (401, 403))
        self.assertIn('signature=', self.by_path('example').data['instances'][0]['extra_data']['src'])


class ExistingContentMigrationTests(TransactionTestCase):
    def test_existing_homepage_and_nested_blocks_are_preserved(self):
        latest = ('cms_shortcodes', '0003_menu')
        original = ('cms_shortcodes', '0001_initial')
        executor = MigrationExecutor(connection)
        executor.migrate([original])
        try:
            apps = executor.loader.project_state([original]).apps
            category = apps.get_model('cms_shortcodes', 'CmsShortcodeCategory').objects.create(name='Text')
            user = get_user_model().objects.create_user(username='cms-migration', email='migration@example.test')
            template = apps.get_model('cms_shortcodes', 'CmsShortcodeTemplate').objects.create(
                name='Блок', creator_id=user.pk, component_type=category,
            )
            page = apps.get_model('cms_shortcodes', 'CmsPage').objects.create(
                name='Главная', slug=None, creator_id=user.pk, is_homepage=True,
            )
            instances = apps.get_model('cms_shortcodes', 'CmsShortcodeInstance').objects
            root = instances.create(uid='old-root', template=template, page=page)
            instances.create(uid='old-child', parent=root, template=template, page=page, extra_data={'text': 'Старый текст'})
            executor = MigrationExecutor(connection)
            executor.migrate([latest])
            migrated = CmsPage.objects.get(pk=page.pk)
            self.assertTrue(migrated.published_homepage)
            self.assertEqual(migrated.full_url, '/shortcodes/home')
            self.assertEqual(migrated.published_data['blocks'][0]['children'][0]['extra_data']['text'], 'Старый текст')
        finally:
            MigrationExecutor(connection).migrate([latest])
