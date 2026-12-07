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

"""PyAMS_zmi.zmi.aside module

This module defines several content providers and viewlets which are used inside PyAMS
management interface navigation panel.
"""

from myams_js.ui import FieldMapping, ui_config
from pyams_security.interfaces.base import VIEW_SYSTEM_PERMISSION
from pyams_template.template import template_config
from pyams_utils.interfaces import MISSING_INFO
from pyams_viewlet.manager import TemplateBasedViewletManager, WeightOrderedViewletManager, \
    viewletmanager_config
from pyams_viewlet.viewlet import viewlet_config
from pyams_zmi.interfaces import IAdminLayer
from pyams_zmi.interfaces.configuration import IZMIConfiguration
from pyams_zmi.interfaces.viewlet import ILeftAsideViewletManager

__docformat__ = 'restructuredtext'


@ui_config(component='nav.sidebar',
           condition=lambda _, x, req:
               req.has_permission(VIEW_SYSTEM_PERMISSION, context=req.context.context),
           mappings={
               'viewlets': FieldMapping('props.config.navigation',
                                        getter=lambda attr, ctx: ctx.get('pyams.page_nav')),
               'version': FieldMapping({
                   'props.config.footer.title': lambda attr, ctx: ctx.version,
                   'props.config.footer.subtitle': lambda attr, ctx: ctx.environment
               })
           })
@viewletmanager_config(name='pyams.page_aside', layer=IAdminLayer,
                       provides=ILeftAsideViewletManager)
@template_config(template='templates/page-aside.pt')
class LeftAsideViewletManager(TemplateBasedViewletManager, WeightOrderedViewletManager):
    """Left aside viewlet manager"""

    @property
    def version(self):
        config = IZMIConfiguration(self.request.root, None)
        if config is not None:
            return f'{config.application_name} {config.version}'
        return MISSING_INFO

    @property
    def environment(self):
        config = IZMIConfiguration(self.request.root, None)
        if config is not None:
            return config.environment
        return MISSING_INFO


@ui_config(condition=lambda _, x: False)
@viewlet_config(name='ajax-gear', layer=IAdminLayer,
                manager=ILeftAsideViewletManager, weight=1)
@template_config(template='templates/ajax-gear.pt')
class AJAXGearViewlet:
    """AJAX gear viewlet"""


@ui_config(condition=lambda _, x: False)
@viewlet_config(name='version', layer=IAdminLayer,
                manager=ILeftAsideViewletManager, weight=999)
@template_config(template='templates/version.pt')
class VersionViewlet:
    """Version viewlet"""
