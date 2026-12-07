#
# Copyright (c) 2015-2020 Thierry Florac <tflorac AT ulthar.net>
# All Rights Reserved.
#
# This software is subject to the provisions of the Zope Public License,
# Version 2.1 (ZPL).  A copy of the ZPL should accompany this distribution.
# THIS SOFTWARE IS PROVIDED "AS IS" AND ANY AND ALL EXPRESS OR IMPLIED
# WARRANTIES ARE DISCLAIMED, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
# WARRANTIES OF TITLE, MERCHANTABILITY, AGAINST INFRINGEMENT, AND FITNESS
# FOR A PARTICULAR PURPOSE.
#

"""PyAMS_zmi.zmi.viewlet.userlinks module

This module provides "pyams.userlinks" viewlet manager as well as other components which are
used to add links on top of PyAMS management interface.
"""

from myams_js.interfaces import IUIConfiguration
from myams_js.ui import UIComponentConfigurator, ui_config
from pyams_security.interfaces.profile import IPublicProfile
from pyams_skin.viewlet.menu import MenuDivider, MenuItem
from pyams_template.template import template_config
from pyams_utils.adapter import adapter_config
from pyams_viewlet.manager import TemplateBasedViewletManager, WeightOrderedViewletManager, \
    viewletmanager_config
from pyams_viewlet.viewlet import viewlet_config
from pyams_zmi.interfaces import IAdminLayer
from pyams_zmi.interfaces.configuration import IZMIConfiguration
from pyams_zmi.interfaces.profile import IUserProfile
from pyams_zmi.interfaces.viewlet import IPageHeaderViewletManager, IUserMenuViewletManager

__docformat__ = 'restructuredtext'

from pyams_zmi import _  # pylint: disable=ungrouped-imports


@ui_config(component='header.spacer')
@viewlet_config(name='header.spacer', layer=IAdminLayer,
                manager=IPageHeaderViewletManager, weight=801)
class HeaderSpacerViewlet:
    """Header spacer viewlet"""
    
    def render(self, template_name=''):
        return ''
    

# @ui_config(component='header.user-menu',
#            mappings={
#                'profile': FieldMapping({
#                    'available_themes': ['light', 'amande', 'fantasy', 'dark'],
#                    'display_name': lambda _, x, request: request.principal.title,
#                    'avatar': lambda _, x: x.profile_icon,
#                    'profile_url': 'user-profile.html',
#                    'logout_url': '/logout'
#                }, prefix='props.config')
#            })
@viewletmanager_config(name='pyams.usermenu', layer=IAdminLayer,
                       manager=IPageHeaderViewletManager, weight=900,
                       provides=IUserMenuViewletManager)
@template_config(template='templates/user-menu.pt')
class UserMenuViewletManager(TemplateBasedViewletManager, WeightOrderedViewletManager):
    """User menu viewlet manager"""

    @property
    def profile(self):
        profile = IUserProfile(self.request, None)
        if not profile.avatar:
            profile = IPublicProfile(self.request, None)
        return profile

    @property
    def profile_icon(self):
        """Profile icon getter"""
        result = None
        profile = self.profile
        if profile is not None:
            result = profile.get_avatar(request=self.request)
        return result or '/--static--/myams/img/profile.png'


@adapter_config(required=(UserMenuViewletManager, IAdminLayer),
                provides=IUIConfiguration)
class UserMenuUIConfiguration(UIComponentConfigurator):
    """User menu UI configuration"""

    def to_ui_config(self, **kwargs):
        viewlet = self.context
        request = self.request
        registry = request.registry
        configuration = IZMIConfiguration(request.root)
        return {
            'component': 'header.user-menu',
            'props': {
                'config': {
                    'display_name': request.principal.title,
                    'avatar': viewlet.profile_icon,
                    'profile_url': 'user-profile.html',
                    'logout_url': '/logout',
                    'available_themes': []  # themes are chosen from user's profile edit form
                }
            }
        }


@viewlet_config(name='username.menu', layer=IAdminLayer,
                manager=IUserMenuViewletManager, weight=1)
class UserNameMenuItem(MenuItem):
    """Logged in user name menu"""

    href = 'user-profile.html'
    modal_target = True

    css_class = 'bg-primary text-white'
    icon_class = 'fa fa-user-circle'

    @property
    def label(self):
        """Label getter"""
        return '<strong>{}</strong>'.format(self.request.principal.title)


@viewlet_config(name='logout.divider', layer=IAdminLayer,
                manager=IUserMenuViewletManager, weight=999)
class LogoutMenuDivider(MenuDivider):
    """Logout menu divider"""


@viewlet_config(name='logout.menu', layer=IAdminLayer,
                manager=IUserMenuViewletManager, weight=1000)
class LogoutMenuItem(MenuItem):
    """Logout menu item"""

    icon_class = 'fa fa-sign-out-alt'
    label = _("Logout")
    href = 'logout'
