from src.core.cms.adp.services import PermissionService
from src.core.integrations.bridge import bridge
from src.core.integrations.module_contracts import MENU_CAN_SEE_ITEM

from .permissions import CanManageShortcodes


@bridge.subscribe_to(MENU_CAN_SEE_ITEM)
def hide_editor_menu(item, user=None, **kwargs):
    if item.module_source != 'modules/cms_shortcodes':
        return None
    permission = CanManageShortcodes()
    if not user or not PermissionService.check_module_permission(
        user, permission.module_name, permission.required_permission,
    ):
        return False
    return None
