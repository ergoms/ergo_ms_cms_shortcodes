from django.db import migrations


def seed_menu(apps, schema_editor):
    from src.core.cms.adp.menu.migration_utils import MenuMigrationHelper

    helper = MenuMigrationHelper(apps, 'modules/cms_shortcodes')
    root = helper.create_route('Конструктор сайта', 'Shortcodes', icon='Braces')
    helper.create_route('Страницы', 'MainShortcodePage', parent=root, icon='Files')
    helper.create_route('Шаблоны блоков', 'Templates', parent=root, icon='Blocks')
    helper.create_route('Разметка сайта', 'Layouts', parent=root, icon='PanelTop')


def remove_menu(apps, schema_editor):
    from src.core.cms.adp.menu.migration_utils import MenuMigrationHelper

    MenuMigrationHelper(apps, 'modules/cms_shortcodes').clear_module_items()


class Migration(migrations.Migration):
    dependencies = [
        ('cms_adp', '0065_retarget_auth_user_foreign_keys'),
        ('cms_shortcodes', '0002_publications'),
    ]
    operations = [migrations.RunPython(seed_menu, remove_menu)]
