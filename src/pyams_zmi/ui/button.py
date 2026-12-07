# All Rights Reserved.
#
# This software is subject to the provisions of the Zope Public License,
# Version 2.1 (ZPL).  A copy of the ZPL should accompany this distribution.
# THIS SOFTWARE IS PROVIDED "AS IS" AND ANY AND ALL EXPRESS OR IMPLIED
# WARRANTIES ARE DISCLAIMED, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
# WARRANTIES OF TITLE, MERCHANTABILITY, AGAINST INFRINGEMENT, AND FITNESS
# FOR A PARTICULAR PURPOSE.
#

from myams_js.interfaces import IActionUIConfiguration, IContentUIConfiguration, IUIConfiguration
from pyams_form.interfaces.button import IButtonAction
from pyams_skin.interfaces.form import IActionButton, ICloseButton, IResetButton, ISubmitButton
from pyams_utils.adapter import adapter_config
from pyams_zmi.interfaces import IAdminLayer
from pyams_zmi.ui.widget import BaseWidgetUIConfiguration

__docformat__ = 'restructuredtext'


BS_VARIANTS = ('primary', 'secondary', 'success', 'danger', 'warning', 'info', 'light', 'dark')


class BaseButtonUIConfiguration(BaseWidgetUIConfiguration):
    """Base button UI configuration adapter"""

    def __init__(self, action, button, request):
        self.action = action
        self.button = button
        self.request = request

    button_type = 'action'
    default_variant = 'info'
    
    @property
    def variant(self):
        btn_classes = filter(lambda x: x in BS_VARIANTS,
                             map(lambda x: x.split('-', 1)[1],
                                 filter(lambda x: x.startswith('btn-'),
                                        self.action.klass.split())))
        return next(btn_classes, self.default_variant)

    @property
    def class_name(self):
        btn_classes = filter(lambda x: not x.startswith('btn-'),
                             self.action.klass.split())
        return ' '.join(btn_classes)

    def get_button_config(self, action):
        translate = self.request.localizer.translate
        return {
            'type': self.button_type,
            'name': action.name,
            'label': translate(action.title),
            'value': translate(action.value),
            'variant': self.variant,
            'class_name': self.class_name
        }

    def to_ui_config(self, **kwargs):
        action = self.action
        action_config = self.request.registry.queryMultiAdapter((action.form.context, self.request, action.form),
                                                                IActionUIConfiguration,
                                                                name=action.__name__)
        if action_config is not None:
            return action_config.get_button_config(action)
        return self.get_button_config(action)


class FormActionUIConfiguration(BaseButtonUIConfiguration):
    """Form action button UI configuration"""

    def __init__(self, context, request, form, action_name):
        action = form.actions.get(action_name)
        super().__init__(action, None, request)
        self.context = context


@adapter_config(required=(IButtonAction, IActionButton, IAdminLayer),
                provides=IUIConfiguration)
class ActionButtonUIConfiguration(BaseButtonUIConfiguration):
    """Action button UI configuration"""

    def to_ui_config(self, **kwargs):
        action = self.action
        translate = self.request.localizer.translate
        action_config = self.request.registry.queryMultiAdapter((action.form.context, self.request, action.form),
                                                                IActionUIConfiguration,
                                                                name=action.__name__)
        if action_config is not None:
            return action_config.get_button_config(action)
        else:
            action_ui_config = {
                'type': 'modal' if getattr(action, 'modal_target', False) else 'redirect',
                'target': getattr(action, 'href', None),
            }
            return {
                'type': self.button_type,
                'name': action.name,
                'label': translate(action.title),
                'value': translate(action.value),
                'variant': self.variant,
                'class_name': self.class_name,
                'action': action_ui_config
            }


@adapter_config(required=(IButtonAction, ISubmitButton, IAdminLayer),
                provides=IUIConfiguration)
class SubmitButtonUIConfiguration(BaseButtonUIConfiguration):
    """Submit button UI configuration"""
    
    button_type = 'submit'
    default_variant = 'primary'


@adapter_config(required=(IButtonAction, IResetButton, IAdminLayer),
                provides=IUIConfiguration)
class ResetButtonUIConfiguration(BaseButtonUIConfiguration):
    """Reset button UI configuration"""

    button_type  = 'reset'
    variant = 'light'


@adapter_config(required=(IButtonAction, ICloseButton, IAdminLayer),
                provides=IUIConfiguration)
class CloseButtonUICOnfiguration(BaseButtonUIConfiguration):
    """Close button UI configuration"""
    
    button_type = 'cancel'
    variant = 'light'
