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
from pyramid.settings import asbool

from myams_js.interfaces import IContentUIConfiguration, ITableColumnUIConfiguration
from myams_js.ui import UIComponentConfigurator, get_content_provider_ui_configuration, get_icon_name
from pyams_security.interfaces import ISecurityManager
from pyams_security.permission import get_edit_permission
from pyams_skin.interfaces.viewlet import IMenuDivider
from pyams_table.column import CheckBoxColumn
from pyams_table.interfaces import IColumn, ITable
from pyams_utils.adapter import adapter_config
from pyams_utils.dict import merge_dict
from pyams_utils.list import boolean_iter
from pyams_utils.registry import get_utility
from pyams_utils.url import absolute_url
from pyams_viewlet.interfaces import IViewletManager
from pyams_zmi.interfaces import IAdminLayer
from pyams_zmi.interfaces.profile import IUserProfile
from pyams_zmi.interfaces.table import IColumnSortData, IInnerTable, ISelectableRowsTable, ISortableTable
from pyams_zmi.table import ActionColumn, AttributeSwitcherColumn, ContentTypeColumn, IconColumn, ReorderColumn, \
    TableActionsColumn, TrashColumn, VisibilityColumn, get_row_editor, get_row_id
from pyams_zmi.utils import get_object_hint, get_object_icon, get_object_name

__docformat__ = 'restructuredtext'

from pyams_zmi import _


#
# Tables configurations
#

def get_cell_content(item, column, colspan: int = 0):
    """Table cell content getter"""
    request = column.table.request
    column_config = request.registry.queryMultiAdapter((column, request),
                                                       ITableColumnUIConfiguration)
    if column_config is not None:
        return column_config.get_cell_content(item, colspan)
    return {}


def get_row_data(table, row):
    """Table row data getter"""
    result = {
        key: value
        for item, column, colspan in row
        for key, value in get_cell_content(item, column, colspan).items()
    }
    if row:
        item = row[0][0]
        editor = get_row_editor(table, item)
        if editor is not None:
            result.update({
                '__rowAction': {
                    'type': 'modal' if editor.modal_target else 'redirect',
                    'target': editor.href,
                    'open_in_new_tab': editor.open_in_new_tab
                },
            })
    return result


@adapter_config(required=(ITable, IAdminLayer),
                provides=IContentUIConfiguration)
class TableContentUIConfiguration(UIComponentConfigurator):
    """Table content UI configuration"""
    
    def __init__(self, context: ITable, request: IRequest):
        super().__init__(context, request)
        self.table = context
    
    def get_column_config(self, column):
        """Get column configuration"""
        request = self.request
        column_config = request.registry.queryMultiAdapter((column, request),
                                                           ITableColumnUIConfiguration)
        if column_config is not None:
            yield from column_config.get_column_config()
    
    def render_row(self, row):
        """Render table row"""
        return get_row_data(self.table, row)
    
    def to_ui_config(self, **kwargs):
        """UI configuration getter"""
        table = self.table
        table_attrs = table.data_attributes.get('table', {})
        result = {
            'component': 'ui.datatable',
            'props': {
                'id': table.id,
                'name': table.id,
                'class_name': table.css_classes.get('table'),
                'responsive': True,
                'searching': asbool(table_attrs.get('data-searching', True)),
                'info': asbool(table_attrs.get('data-info', True)),
                'paging': asbool(table_attrs.get('data-paging', True)),
                'columns': [{
                    'width': '1%',
                    'responsive_control': True,
                    'class_name': 'text-center'
                }] + [
                    config
                    for column in table.columns
                    for config in self.get_column_config(column)
                ],
                'order': [],
                'data': [
                    self.render_row(row)
                    for row in table.rows
                ],
                'options': {
                    'row_id': 'id'
                }
            }
        }
        order = table_attrs.get('data-ams-order')
        if order is not None:
            result['props']['order'] = [order.split(',')]
        sm = get_utility(ISecurityManager)
        if sm.authenticated_userid(self.request) is not None:
            profile = IUserProfile(self.request, None)
            if profile is not None:
                result['props']['page_length'] = profile.tables_length
        return result


@adapter_config(required=(ISortableTable, IAdminLayer),
                provides=IContentUIConfiguration)
class SortableTableContentUIConfiguration(TableContentUIConfiguration):
    """Sortable table content UI configuration"""
    
    def to_ui_config(self, **kwargs):
        container = self.table.container_class(self.table.context)
        result = super().to_ui_config(**kwargs)
        for column in result.get('props', {}).get('columns', [])[1:]:
            column['orderable'] = False
        result = merge_dict({
            'props': {
                'extensions': [
                    'rowreorder'
                ],
                'ordering': True,
                'options': {
                    'row_id': 'id',
                    'row_reorder': {
                        'data_src': '__rowOrder',
                        'selector': 'td.reorder'
                    }
                },
                'event_actions': {
                    'row_reorder': {
                        'type': 'api',
                        'method': 'POST',
                        'target': absolute_url(container, self.request, 'reorder.json'),
                        'payload_spec': {
                            'source': 'all',
                            'as': 'order',
                            'row_map': {
                                'name': '{name}',
                                'position': '{__rowOrder}'
                            }
                        }
                    }
                }
            }
        }, result)
        result['props']['order'] = [[1, 'asc'],]
        return result


@adapter_config(required=(ISelectableRowsTable, IAdminLayer),
                provides=IContentUIConfiguration)
class SelectableRowsTableContentUIConfiguration(TableContentUIConfiguration):
    """Selectable rows table content UI configuration"""
    
    def to_ui_config(self, **kwargs):
        return merge_dict({
            'props': {
                'select': {
                    'style': 'multi',
                    'header_checkbox': True
                }
            }
        }, super().to_ui_config(**kwargs))


@adapter_config(required=(IInnerTable, IAdminLayer),
                provides=IContentUIConfiguration)
class InnerTableContentUIConfiguration(UIComponentConfigurator):
    """Inner table content UI configuration"""
    
    def __init__(self, context: IInnerTable, request: IRequest):
        super().__init__(context, request)
        self.table = context.table
    
    def to_ui_config(self, **kwargs):
        request = self.request
        table = self.table
        has_values, values = boolean_iter(table.values)
        if (not has_values) and not getattr(table, 'display_if_empty', False):
            return None
        table_config = request.registry.queryMultiAdapter((table, request), IContentUIConfiguration)
        if table_config is not None:
            table_ui_config = table_config.to_ui_config(**kwargs)
            if table_ui_config is not None:
                configs = [table_ui_config]
                toolbar_config = get_content_provider_ui_configuration('pyams.toolbar', table, request)
                if toolbar_config is not None:
                    merge_dict({
                        'props': {
                            'class_name': 'myams-toolbar d-flex flex-row justify-content-end align-items-center',
                            'bare': False
                        }
                    }, toolbar_config)
                    configs.insert(0, toolbar_config)
                translate = self.request.localizer.translate
                return {
                    'component': 'ui.card',
                    'props': {
                        'class_name': 'fieldset-card',
                        'icon': get_icon_name(self.context.icon_class),
                        'title': translate(self.context.table_label),
                        'items': configs
                    }
                }


#
# Table columns configuration
#

@adapter_config(required=(IColumn, IAdminLayer),
                provides=ITableColumnUIConfiguration)
class ColumnContentUIConfiguration(UIComponentConfigurator):
    """Column content UI configuration"""

    def get_column_config(self, **kwargs):
        """Column configuration getter"""
        column = self.context
        result = {
            'data': column.id,
            'title': column.header,
        }
        if IColumnSortData.providedBy(column):
            result['sort_field'] = f'__sort::{self.context.id}'
        yield result

    def get_cell_content(self, item, colspan):
        """Cell content getter"""
        column = self.context
        result = {
            'id': get_row_id(column.table, item),
            'name': get_object_name(item, self.request),
            self.context.id: self.context.render_cell(item)
        }
        css_class = column.table.get_css_class('tr', '')
        css_class = column.table.get_css_highlight_class(column, item, css_class)
        if css_class:
            result['^DT_RowClass^'] = css_class
        if IColumnSortData.providedBy(column):
            result[f'__sort::{column.id}'] = column.get_sort_value(item)
        return result


@adapter_config(required=(ContentTypeColumn, IAdminLayer),
                provides=ITableColumnUIConfiguration)
class ContentTypeColumnUIConfiguration(ColumnContentUIConfiguration):
    """Content type column UI configuration"""

    def get_column_config(self, **kwargs):
        """Column configuration getter"""
        yield {
            'width': '24px',
            'actions': [
                {
                    'icon': f'{{__iconName::{self.context.id}}}',
                    'title': f'{{__iconHint::{self.context.id}}}'
                }
            ]
        }

    def get_cell_content(self, item, colspan):
        """Cell content getter"""
        icon = get_object_icon(item, self.request, self.context.table)
        if icon:
            return {
                f'__iconName::{self.context.id}': get_icon_name(icon),
                f'__iconHint::{self.context.id}': get_object_hint(item, self.request, self.context.table)
            }


@adapter_config(required=(IconColumn, IAdminLayer),
                provides=ITableColumnUIConfiguration)
class IconColumnUIConfiguration(ColumnContentUIConfiguration):
    """Icon column UI configuration"""

    def get_column_config(self, **kwargs):
        """Column configuration getter"""
        yield {
            'width': '24px',
            'actions': [
                {
                    'icon': f'{{__iconName::{self.context.id}}}',
                    'title': f'{{__iconHint::{self.context.id}}}'
                }
            ]
        }

    def get_cell_content(self, item, colspan):
        """Cell content getter"""
        icon = self.context.get_icon(item)
        if icon:
            return {
                f'__iconName::{self.context.id}': get_icon_name(self.context.get_icon_class(item)),
                f'__iconHint::{self.context.id}': self.context.get_icon_hint(item),
            }
        return {}


@adapter_config(required=(ActionColumn, IAdminLayer),
                provides=ITableColumnUIConfiguration)
class ActionColumnUIConfiguration(ColumnContentUIConfiguration):
    """Action column UI configuration"""

    def get_column_config(self, **kwargs):
        """Column configuration getter"""
        column_id = self.context.id
        yield {
            'width': '24px',
            'data': None,
            'default_content': '',
            'actions': [
                {
                    'type': f'{{__actionType::{column_id}}}',
                    'method': f'{{__actionMethod::{column_id}}}',
                    'target': f'{{__actionTarget::{column_id}}}',
                    'icon': f'{{__iconName::{column_id}}}',
                    'title': f'{{__iconHint::{column_id}}}',
                }
            ]
        }

    def get_action_type(self, item):
        """Get action type"""
        column = self.context
        return 'modal' if column.modal_target else 'content' if column.target == '#content' else 'redirect'

    def get_action_target(self, item):
        """Get action target"""
        return self.context.get_url(item)

    def get_cell_content(self, item, colspan):
        """Cell content getter"""
        column = self.context
        if not column.is_visible(item):
            return {}
        return {
            f'__iconName::{column.id}': get_icon_name(column.get_icon_class(item)),
            f'__iconHint::{column.id}': column.get_icon_hint(item),
            f'__actionType::{column.id}': self.get_action_type(item),
            f'__actionTarget::{column.id}': self.get_action_target(item),
        }


@adapter_config(required=(AttributeSwitcherColumn, IAdminLayer),
                provides=ITableColumnUIConfiguration)
class AttributeSwitcherColumnUIConfiguration(ActionColumnUIConfiguration):
    """Attribute switcher column UI configuration"""
    
    def get_column_config(self, **kwargs):
        """Column configuration getter"""
        column = self.context
        yield {
            'width': '24px',
            'data': None,
            'default_content': '',
            'actions': [
                {
                    'type': 'api',
                    'method': 'POST',
                    'target': f'{{__actionTarget::{column.id}}}',
                    'payload': {
                        'object_name': '{name}',
                        'attribute_name': column.attribute_name
                    },
                    'icon': f'{{__iconName::{column.id}}}',
                    'title': f'{{__iconHint::{column.id}}}',
                    'class_name': f'{{__className::{column.id}}}'
                }
            ]
        }

    def get_cell_content(self, item, colspan):
        """Cell content getter"""
        column = self.context
        request = self.request
        result = {
            f'__className::{column.id}':
                    'text-danger opacity-50' if not getattr(item, column.attribute_name) else '',
            f'__iconName::{column.id}': get_icon_name(column.get_icon_class(item)),
            f'__iconHint::{column.id}': column.get_icon_hint(item)
        }
        permission = get_edit_permission(request, item)
        if column.is_visible(item) and request.has_permission(permission, context=item):
            result.update({
                f'__actionTarget::{column.id}': self.get_action_target(item)
            })
        return result

    def get_action_target(self, item):
        return absolute_url(item.__parent__, self.request, self.context.attribute_switcher)


@adapter_config(required=(VisibilityColumn, IAdminLayer),
                provides=ITableColumnUIConfiguration)
class VisibilitySwitcherColumnUIConfiguration(AttributeSwitcherColumnUIConfiguration):
    """Visibility switcher column UI configuration"""


@adapter_config(required=(ReorderColumn, IAdminLayer),
                provides=ITableColumnUIConfiguration)
class ReorderColumnUIConfiguration(ColumnContentUIConfiguration):
    """Reorder column UI configuration"""
    
    def get_column_config(self, **kwargs):
        """Column configuration getter"""
        if self.context.has_permission(self.context.context):
            yield {
                'data': '__rowOrder',
                'visible': False,
                'searchable': False,
                'orderable': True
            }
            yield {
                'width': '32px',
                'data': None,
                'default_content': '',
                'searchable': False,
                'orderable': False,
                'class_name': 'reorder',
                'actions': [
                    {
                        'icon': f'{{__iconName::{self.context.id}}}',
                        'title': f'{{__iconHint::{self.context.id}}}',
                        'class_name': 'text-secondary'
                    }
                ]
            }
    
    def get_cell_content(self, item, colspan):
        """Cell content getter"""
        keys = item.__parent__.keys()
        if not hasattr(keys, 'index'):
            keys = list(keys)
        return {
            'name': item.__name__,
            '__rowOrder': keys.index(item.__name__),
            f'__iconName::{self.context.id}': 'fa6/FaGripVertical',
            f'__iconHint::{self.context.id}': self.request.localizer.translate(_("Drag to reorder rows"))
        }


@adapter_config(required=(CheckBoxColumn, IAdminLayer),
                provides=ITableColumnUIConfiguration)
class CheckBoxColumnUIConfiguration(ColumnContentUIConfiguration):
    """Check box column UI configuration"""
    
    def get_column_config(self, **kwargs):
        """Column configuration getter"""
        yield {
            'width': '1%',
            'select_checkbox': True,
            'class_name': 'text-center'
        }
        
    def get_cell_content(self, item, colspan):
        """Cell content getter"""
        return {
            'selected_value': self.context.get_item_value(item)
        }


@adapter_config(required=(TrashColumn, IAdminLayer),
                provides=ITableColumnUIConfiguration)
class TrashColumnUIConfiguration(ActionColumnUIConfiguration):
    """Trash column UI configuration"""
    
    def get_column_config(self, **kwargs):
        """Column configuration getter"""
        translate = self.request.localizer.translate
        yield {
            'width': '24px',
            'data': None,
            'default_content': '',
            'actions': [
                {
                    'type': 'api',
                    'method': 'POST',
                    'target': f'{{__actionTarget::{self.context.id}}}',
                    'payload': {
                        'object_name': '{name}'
                    },
                    'icon': f'{{__iconName::{self.context.id}}}',
                    'title': f'{{__iconHint::{self.context.id}}}',
                    'confirm': {
                        'title': translate(_("Confirm deletion")),
                        'message': translate(_("This deletion is permanent, deleted item can't be restored.\n"
                                               "Do you confirm?")),
                        'ok_label': translate(_("Delete item")),
                        'cancel_label': translate(_("Cancel"))
                    }
                }
            ]
        }

    def get_cell_content(self, item, colspan):
        """Cell content getter"""
        if not self.context.has_permission(item):
            return {}
        result = {
            'name': item.__name__,
            f'__iconName::{self.context.id}': get_icon_name(self.context.get_icon_class(item)),
            f'__iconHint::{self.context.id}': self.context.get_icon_hint(item),
        }
        if self.context.is_visible(item):
            result.update({
                f'__actionTarget::{self.context.id}': self.get_action_target(item)
            })
        return result

    def get_action_target(self, item):
        return absolute_url(item.__parent__, self.request,
                            self.context.object_data.get('ams-delete-target', 'delete-element.json'))


@adapter_config(required=(TableActionsColumn, IAdminLayer),
                provides=ITableColumnUIConfiguration)
class TableActionsColumnUIConfiguration(ActionColumnUIConfiguration):
    """Table actions column UI configuration"""
    
    def get_column_config(self, **kwargs):
        """Column configuration getter"""
        yield {
            'data': None,
            'default_content': '',
            'display': 'dropdown',
            'label': f'{{__menuLabel::{self.context.id}}}',
            'actionsField': f'__actions::{self.context.id}'
        }
        
    def get_cell_content(self, item, colspan):
        """Cell content getter"""
        registry = self.request.registry
        item_actions = registry.queryMultiAdapter((item, self.request, self.context.table),
                                                  IViewletManager,
                                                  name='pyams.table_actions')
        if item_actions is None:
            return {}
        translate = self.request.localizer.translate
        item_actions.update()
        actions = []
        for menu in item_actions.viewlets:
            if IMenuDivider.providedBy(menu):
                actions.append({
                    'label': '--'
                })
            else:
                actions.append({
                    'type': 'modal' if menu.modal_target else 'redirect',
                    'target': menu.get_href(),
                    'label': translate(menu.label),
                })
        return {
            'name': item.__name__,
            f'__menuLabel::{self.context.id}': translate(item_actions.label),
            f'__actions::{self.context.id}': actions
        }
