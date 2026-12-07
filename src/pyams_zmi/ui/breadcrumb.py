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
from pyams_layer.interfaces import IPyAMSLayer
from pyams_skin.interfaces.view import IModalPage
from pyams_skin.viewlet.breadcrumb import BreadcrumbsContentProvider
from pyams_utils.adapter import ContextRequestAdapter, adapter_config

__docformat__ = 'restructuredtext'


@adapter_config(required=(BreadcrumbsContentProvider, IPyAMSLayer),
                provides=IUIConfiguration)
class BreadcrumbsUIConfiguration(ContextRequestAdapter):
    """Breadcrumbs UI configuration adapter"""
    
    def __new__(cls, context, request):
        if IModalPage.providedBy(context.view):
            return None
        return ContextRequestAdapter.__new__(cls)
        
    def to_ui_config(self, **kwargs):
        """UI configuration getter"""
        result = []
        translate = self.request.localizer.translate
        append = result.append
        for item in self.context.items:
            item_output = {
                'label': translate(item.label)
            }
            if item.view_name:
                item_output['action'] = {
                    'type': 'redirect',
                    'target': item.get_href()
                }
            append(item_output)
        return {
            'component': 'nav.breadcrumb',
            'props': {
                'items': result
            }
        }
