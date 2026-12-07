# All Rights Reserved.
#
# This software is subject to the provisions of the Zope Public License,
# Version 2.1 (ZPL).  A copy of the ZPL should accompany this distribution.
# THIS SOFTWARE IS PROVIDED "AS IS" AND ANY AND ALL EXPRESS OR IMPLIED
# WARRANTIES ARE DISCLAIMED, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
# WARRANTIES OF TITLE, MERCHANTABILITY, AGAINST INFRINGEMENT, AND FITNESS
# FOR A PARTICULAR PURPOSE.
#

from myams_js.interfaces import IUIConfiguration
from myams_js.ui import UIComponentConfigurator, get_icon_name
from pyams_skin.interfaces.viewlet import IDropdownMenu, IDropdownMenuItem, IMenuDivider, IMenuItem
from pyams_utils.adapter import adapter_config
from pyams_utils.dict import DotDict
from pyams_utils.url import absolute_url
from pyams_zmi.interfaces import IAdminLayer

__docformat__ = 'restructuredtext'


@adapter_config(required=(IDropdownMenu, IAdminLayer),
                provides=IUIConfiguration)
class DropdownMenuUIConfiguration(UIComponentConfigurator):
    """Dropdown menu UI configuration adapter"""

    def to_ui_config(self, **kwargs):
        menu = self.context
        request = self.request
        translate = request.localizer.translate
        return DotDict({
            'component': 'ui.dropdown-menu',
            'props': {
                'label': translate(menu.label) if menu.label else None,
                'tooltip': translate(menu.hint) if getattr(menu, 'hint', None) else None,
                'variant': menu.status,
                'class_name': menu.css_class,
                'icon': get_icon_name(menu.icon_class),
                'items': self.get_menu_items(**kwargs)
            }
        })

    def get_menu_items(self, **kwargs):
        """Menu items getter"""
        menu = self.context
        request = self.request
        registry = request.registry
        return [
            registry.getMultiAdapter((viewlet, request), IUIConfiguration).to_ui_config(**kwargs)
            for viewlet in menu.viewlets
        ]


@adapter_config(required=(IMenuItem, IAdminLayer),
                provides=IUIConfiguration)
class MenuItemUIConfiguration(UIComponentConfigurator):
    """Menu item UI configuration adapter"""

    def to_ui_config(self, **kwargs):
        menu_item = self.context
        translate = self.request.localizer.translate
        href = menu_item.get_href()
        if href.startswith('#'):
            href = absolute_url(menu_item.context, self.request, href[1:])
        return DotDict({
            'component': 'ui.dropdown-option',
            'props': {
                'label': translate(menu_item.label) if menu_item.label else None,
                'sub_label': translate(menu_item.sub_label) if menu_item.sub_label else None,
                'icon': get_icon_name(menu_item.icon_class),
                'action': {
                    'type': 'modal' if menu_item.modal_target else 'redirect',
                    'target': href
                }
            }
        })


@adapter_config(required=(IDropdownMenuItem, IAdminLayer),
                provides=IUIConfiguration)
class DropdownMenuItemUIConfiguration(UIComponentConfigurator):
    """Dropdown menu item UI configuration adapter"""

    def to_ui_config(self, **kwargs):
        menu_item = self.context
        translate = self.request.localizer.translate
        return DotDict({
            'component': 'ui.dropdown-option',
            'props': {
                'label': translate(menu_item.label) if menu_item.label else None,
                'sub_label': translate(menu_item.sub_label) if menu_item.sub_label else None,
                'icon': get_icon_name(menu_item.icon_class),
                'action': {
                    'type': menu_item.action_type,
                    'method': menu_item.action_method,
                    'target': menu_item.action_target,
                    'payload': menu_item.action_payload
                }
            }
        })


@adapter_config(required=(IMenuDivider, IAdminLayer),
                provides=IUIConfiguration)
class MenuDividerUIConfiguration(UIComponentConfigurator):
    """Menu divider UI configuration adapter"""

    def to_ui_config(self, **kwargs):
        return {
            'component': 'ui.dropdown-divider'
        }
