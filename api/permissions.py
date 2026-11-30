from src.core.cms.adp.base_permissions import BaseModulePermission


class CanManageShortcodes(BaseModulePermission):
    module_name = 'cms_shortcodes'
    required_permission = 'manage'
