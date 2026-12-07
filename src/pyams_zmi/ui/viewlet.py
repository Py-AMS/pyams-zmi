# All Rights Reserved.
#
# This software is subject to the provisions of the Zope Public License,
# Version 2.1 (ZPL).  A copy of the ZPL should accompany this distribution.
# THIS SOFTWARE IS PROVIDED "AS IS" AND ANY AND ALL EXPRESS OR IMPLIED
# WARRANTIES ARE DISCLAIMED, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
# WARRANTIES OF TITLE, MERCHANTABILITY, AGAINST INFRINGEMENT, AND FITNESS
# FOR A PARTICULAR PURPOSE.
#

from inspect import isgenerator

from pyramid.interfaces import IRequest

from myams_js.interfaces import IContentUIConfiguration, IUIConfiguration
from myams_js.ui import UIComponentConfigurator
from pyams_utils.adapter import adapter_config
from pyams_viewlet.interfaces import IViewletManager

__docformat__ = 'restructuredtext'


@adapter_config(required=(IViewletManager, IRequest),
                provides=IUIConfiguration)
class ViewletManagerUIConfiguration(UIComponentConfigurator):
    """Viewlet manager UI configuration"""
    
    def to_ui_config(self, **kwargs):
        request = self.request
        content = []
        append = content.append
        for viewlet in self.context.viewlets:
            viewlet_config = request.registry.queryMultiAdapter((viewlet, request), IUIConfiguration)
            if viewlet_config is None:
                viewlet_config = request.registry.queryMultiAdapter((viewlet, request), IContentUIConfiguration)
            if viewlet_config is not None:
                viewlet_ui_config = viewlet_config.to_ui_config(**kwargs)
                if isgenerator(viewlet_ui_config):
                    for config in viewlet_ui_config:
                        append(config)
                elif viewlet_ui_config:
                    append(viewlet_ui_config)
        if content:
            return {
                'component': 'ui.div',
                'props': {
                    'bare': True,
                    'content': list(filter(bool, content))
                }
            }
