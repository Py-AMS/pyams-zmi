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
from pyams_skin.interfaces.viewlet import IContextAction, IContextActionsViewletManager
from pyams_utils.adapter import adapter_config
from pyams_zmi.interfaces import IAdminLayer

__docformat__ = 'restructuredtext'


@adapter_config(required=(IContextActionsViewletManager, IAdminLayer),
                provides=IUIConfiguration)
class ContextActionsViewletManagerUIConfiguration(UIComponentConfigurator):
    """Context actions viewlet manager UI configuration"""

    def to_ui_config(self, **kwargs):
        return {
            'component': 'ui.button-group',
            'props': {
                'items': self.context.viewlets
            }
        }


@adapter_config(required=(IContextAction, IAdminLayer),
                provides=IUIConfiguration)
class ContextActionUIConfiguration(UIComponentConfigurator):
    """Context action UI configuration"""

    def to_ui_config(self, **kwargs):
        action = self.context
        action_target = action.get_href().replace('#', '/')
        translate = self.request.localizer.translate
        return {
            'component': 'ui.button',
            'props': {
                'title': translate(action.label) if action.label else None,
                'variant': action.status,
                'class_name': action.css_class,
                'icon': get_icon_name(action.icon_class),
                'tooltip': translate(action.hint) if action.hint else None,
                'action': {
                    'type': 'modal' if action.modal_target else 'redirect',
                    'target': action_target,
                    'open_in_new_tab': action.target == '_blank',
                    'signed_url_endpoint': f'{action_target}/get-secured-token.json' if getattr(action, 'require_secured_token', False) else None,
                }
            }
        }


def get_json_navigation_event(action_type, **kwargs):
    """Get navigation event"""
    result = {
        'type': 'navigation:action',
        'payload': {
            'action': {
                'type': action_type,
            }
        }
    }
    if kwargs:
        result['payload']['action'].update(kwargs)
    return result
