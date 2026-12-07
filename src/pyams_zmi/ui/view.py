# All Rights Reserved.
#
# This software is subject to the provisions of the Zope Public License,
# Version 2.1 (ZPL).  A copy of the ZPL should accompany this distribution.
# THIS SOFTWARE IS PROVIDED "AS IS" AND ANY AND ALL EXPRESS OR IMPLIED
# WARRANTIES ARE DISCLAIMED, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
# WARRANTIES OF TITLE, MERCHANTABILITY, AGAINST INFRINGEMENT, AND FITNESS
# FOR A PARTICULAR PURPOSE.
#

from pyramid.interfaces import IRequest

from myams_js.interfaces import IContentUIConfiguration, IUIConfiguration
from myams_js.ui import UIComponentConfigurator
from pyams_utils.adapter import adapter_config
from pyams_utils.dict import merge_dict
from pyams_zmi.interfaces import IAdminLayer, ICompositeAdminView
from pyams_zmi.interfaces.table import IMultipleTableView, ITableAdminView
from pyams_zmi.ui import InnerPageUIConfiguration

__docformat__ = 'restructuredtext'


@adapter_config(required=(ITableAdminView, IAdminLayer),
                provides=IUIConfiguration)
class InnerTableUIConfiguration(InnerPageUIConfiguration):
    """Inner table UI configuration adapter"""

    def get_card_config(self, result, view, request, **kwargs):
        """Card configuration getter"""
        translate = request.localizer.translate
        return merge_dict({
            'props': {
                'title': translate(view.table_label)
            }
        }, super().get_card_config(result, view, request, **kwargs))


@adapter_config(required=(ITableAdminView, IAdminLayer),
                provides=IContentUIConfiguration)
class TableViewContentUIConfiguration(UIComponentConfigurator):
    """Table content UI configuration"""

    def __init__(self, context: ITableAdminView, request: IRequest):
        super().__init__(context, request)
        self.table = context.table

    def to_ui_config(self, **kwargs):
        request = self.request
        table_config = request.registry.queryMultiAdapter((self.table, request),
                                                          IContentUIConfiguration)
        if table_config is not None:
            return table_config.to_ui_config(**kwargs)
        return []


@adapter_config(required=(IMultipleTableView, IAdminLayer),
                provides=IUIConfiguration)
class MultipleTableUIConfiguration(InnerPageUIConfiguration):
    """Multiple table UI configuration adapter"""
    
    def get_card_config(self, result, view, request, **kwargs):
        """Card configuration getter"""
        translate = request.localizer.translate
        result = merge_dict({
            'props': {
                'title': translate(view.table_label or view.title)
            }
        }, super().get_card_config(result, view, request, **kwargs))
        children = []
        for table_view in self.context.tables:
            table_config = request.registry.queryMultiAdapter((table_view, request),
                                                              IContentUIConfiguration)
            if table_config is not None:
                table_ui_config = table_config.to_ui_config(**kwargs)
                if table_ui_config is not None:
                    children.append(table_ui_config)
        result['children'] = children
        return result


@adapter_config(required=(ICompositeAdminView, IAdminLayer),
                provides=IUIConfiguration)
class CompositeAdminViewUIConfiguration(InnerPageUIConfiguration):
    """Composite admin view UI configuration adapter"""

    def get_card_config(self, result, view, request, **kwargs):
        """Card configuration getter"""
        translate = request.localizer.translate
        result = merge_dict({
            'props': {
                'title': translate(view.title)
            }
        }, super().get_card_config(result, view, request, **kwargs))
        children = []
        for inner_view in view.views:
            inner_view_config = request.registry.queryMultiAdapter((inner_view, request),
                                                                   IContentUIConfiguration)
            if inner_view_config is not None:
                inner_view_ui_config = inner_view_config.to_ui_config(**kwargs)
                if inner_view_ui_config is not None:
                    children.append(inner_view_ui_config)
        result['children'] = children
        return result
