=========================
PyAMS_zmi.ui.table module
=========================

This module provides UI configurations for tables and tables columns.

    >>> from pprint import pprint
    >>> from pyramid.testing import setUp, tearDown
    >>> from pyams_utils.testing import DummyRequest
    >>> config = setUp(hook_zca=True)

    >>> from cornice import includeme as include_cornice
    >>> include_cornice(config)
    >>> from cornice_swagger import includeme as include_swagger
    >>> include_swagger(config)
    >>> from pyams_utils import includeme as include_utils
    >>> include_utils(config)
    >>> from pyams_form import includeme as include_form
    >>> include_form(config)
    >>> from pyams_skin import includeme as include_skin
    >>> include_skin(config)
    >>> from pyams_table import includeme as include_table
    >>> include_table(config)
    >>> from pyams_zmi import includeme as include_zmi
    >>> include_zmi(config)

    >>> from zope.i18n.locales import locales
    >>> from zope.interface import Interface, alsoProvides, implementer
    >>> from zope.schema import Bool, TextLine
    >>> from zope.schema.fieldproperty import FieldProperty
    >>> from myams_js.interfaces import IUIConfiguration

    >>> from datetime import datetime, timezone
    >>> from zope.container.ordered import OrderedContainer
    >>> from zope.i18n.locales import locales
    >>> from zope.interface import Interface, alsoProvides, implementer
    >>> from myams_js.interfaces import IContentUIConfiguration, ITableColumnUIConfiguration
    >>> from pyams_security.interfaces import ISecurityManager
    >>> from pyams_table.column import CheckBoxColumn, GetAttrColumn, add_column
    >>> from pyams_zmi.interfaces import IAdminLayer
    >>> from pyams_zmi.table import ActionColumn, ContentTypeColumn, DateColumn, IconColumn, \
    ...     ReorderColumn, Table, TableActionsColumn, TrashColumn, VisibilityColumn

    >>> @implementer(ISecurityManager)
    ... class SecurityManager:
    ...     def authenticated_userid(self, request):
    ...         return getattr(request, 'test_userid', None)
    >>> config.registry.registerUtility(SecurityManager(), ISecurityManager)

    >>> class Item:
    ...     def __init__(self, title, visible=True, modified=None):
    ...         self.title = title
    ...         self.visible = visible
    ...         self.modified = modified

    >>> container = OrderedContainer()
    >>> container.__name__ = ''
    >>> container.__parent__ = None
    >>> container['first'] = Item('First item', modified=datetime(2024, 1, 2, tzinfo=timezone.utc))
    >>> container['second'] = Item('Second item', visible=False)

    >>> request = DummyRequest(context=container)
    >>> request.locale = locales.getLocale('en')
    >>> alsoProvides(request, IAdminLayer)

    >>> class TestTable(Table):
    ...     prefix = 'table'
    ...     def setup_columns(self):
    ...         return [
    ...             add_column(self, GetAttrColumn, 'title', header='Title', attr_name='title',
    ...                        weight=10),
    ...             add_column(self, DateColumn, 'modified', header='Modified', attr_name='modified',
    ...                        weight=20)
    ...         ]


Tables configuration
--------------------

Tables are rendered as datatables components; columns configurations are provided by
*ITableColumnUIConfiguration* adapters:

    >>> table = TestTable(container, request)
    >>> table.update()
    >>> [column.id for column in table.columns]
    ['table-title-0', 'table-modified-1']

    >>> configuration = config.registry.queryMultiAdapter((table, request), IContentUIConfiguration)
    >>> configuration
    <pyams_zmi.ui.table.TableContentUIConfiguration object at 0x...>
    >>> pprint(configuration.to_ui_config())
    {'component': 'ui.datatable',
     'props': {'class_name': 'table-sm datatable w-100',
               'columns': [{'class_name': 'text-center',
                            'responsive_control': True,
                            'width': '1%'},
                           {'data': 'table-title-0', 'title': 'Title'},
                           {'data': 'table-modified-1',
                            'sort_field': '__sort::table-modified-1',
                            'title': 'Modified'}],
               'data': [{'__sort::table-modified-1': '2024-01-02T00:00:00+00:00',
                         'id': 'td::item::...',
                         'name': 'first',
                         'table-modified-1': '02/01/2024',
                         'table-title-0': 'First item'},
                        {'__sort::table-modified-1': None,
                         'id': 'td::item::...',
                         'name': 'second',
                         'table-modified-1': '--',
                         'table-title-0': 'Second item'}],
               'id': 'table_...',
               'info': True,
               'name': 'table_...',
               'options': {'row_id': 'id'},
               'order': [['1', 'asc']],
               'paging': True,
               'responsive': True,
               'searching': True}}

Some table properties are extracted from table data attributes:

    >>> table.data_attributes['table'].update({
    ...     'data-searching': 'false',
    ...     'data-info': 'false',
    ...     'data-paging': 'false',
    ...     'data-ams-order': '2,desc'
    ... })
    >>> props = configuration.to_ui_config()['props']
    >>> props['searching'], props['info'], props['paging'], props['order']
    (False, False, False, [['2', 'desc']])

Page length is extracted from authenticated user profile:

    >>> from pyams_zmi.interfaces.profile import IUserProfile
    >>> class UserProfile:
    ...     tables_length = 50
    >>> config.registry.registerAdapter(lambda request: UserProfile(), (IAdminLayer,), IUserProfile)

    >>> 'page_length' in props
    False
    >>> request.test_userid = 'admin'
    >>> configuration.to_ui_config()['props']['page_length']
    50
    >>> del request.test_userid


Rows data
---------

Rows data are built from all row cells contents:

    >>> from pyams_zmi.ui.table import get_cell_content, get_row_data

    >>> row = table.rows[0]
    >>> pprint(get_row_data(table, row))
    {'__sort::table-modified-1': '2024-01-02T00:00:00+00:00',
     'id': 'td::item::...',
     'name': 'first',
     'table-modified-1': '02/01/2024',
     'table-title-0': 'First item'}
    >>> get_row_data(table, [])
    {}

Columns without UI configuration are providing an empty content:

    >>> class UnknownColumn:
    ...     table = table
    >>> get_cell_content(container['first'], UnknownColumn())
    {}

A row action is added if a table element editor is available:

    >>> from pyams_zmi.interfaces.table import ITableElementEditor
    >>> from pyams_zmi.table import TableElementEditor

    >>> config.registry.registerAdapter(TableElementEditor, (Item, IAdminLayer, TestTable),
    ...                                 ITableElementEditor)
    >>> get_row_data(table, row)['__rowAction']
    {'type': 'modal', 'target': 'http://example.com/first/properties.html', 'open_in_new_tab': False}

    >>> class RedirectEditor(TableElementEditor):
    ...     view_name = 'edit.html'
    ...     modal_target = False
    >>> config.registry.registerAdapter(RedirectEditor, (Item, IAdminLayer, TestTable),
    ...                                 ITableElementEditor)
    >>> get_row_data(table, row)['__rowAction']
    {'type': 'redirect', 'target': 'http://example.com/first/edit.html', 'open_in_new_tab': False}

    >>> config.registry.unregisterAdapter(RedirectEditor, (Item, IAdminLayer, TestTable),
    ...                                   ITableElementEditor)
    True


Sortable tables
---------------

Sortable tables are using the "rowreorder" extension; columns are not orderable:

    >>> from pyams_zmi.table import SortableTable

    >>> class TestSortableTable(SortableTable):
    ...     prefix = 'sortable'
    ...     def setup_columns(self):
    ...         return [
    ...             add_column(self, ReorderColumn, 'reorder', weight=1),
    ...             add_column(self, GetAttrColumn, 'title', header='Title', attr_name='title',
    ...                        weight=10)
    ...         ]

    >>> sortable = TestSortableTable(container, request)
    >>> sortable.update()
    >>> configuration = config.registry.queryMultiAdapter((sortable, request),
    ...                                                   IContentUIConfiguration)
    >>> configuration
    <pyams_zmi.ui.table.SortableTableContentUIConfiguration object at 0x...>
    >>> pprint(configuration.to_ui_config())
    {'component': 'ui.datatable',
     'props': {'class_name': 'table-sm datatable w-100',
               'columns': [{'class_name': 'text-center',
                            'responsive_control': True,
                            'width': '1%'},
                           {'data': '__rowOrder',
                            'orderable': False,
                            'searchable': False,
                            'visible': False},
                           {'actions': [{'class_name': 'text-secondary',
                                         'icon': '{__iconName::sortable-reorder-0}',
                                         'title': '{__iconHint::sortable-reorder-0}'}],
                            'class_name': 'reorder',
                            'data': None,
                            'default_content': '',
                            'orderable': False,
                            'searchable': False,
                            'width': '32px'},
                           {'data': 'sortable-title-1',
                            'orderable': False,
                            'title': 'Title'}],
               'data': [{'__iconHint::sortable-reorder-0': 'Drag to reorder rows',
                         '__iconName::sortable-reorder-0': 'fa6/FaGripVertical',
                         '__rowOrder': 0,
                         'id': 'td::item::...',
                         'name': 'first',
                         'sortable-title-1': 'First item'},
                        {'__iconHint::sortable-reorder-0': 'Drag to reorder rows',
                         '__iconName::sortable-reorder-0': 'fa6/FaGripVertical',
                         '__rowOrder': 1,
                         'id': 'td::item::...',
                         'name': 'second',
                         'sortable-title-1': 'Second item'}],
               'event_actions': {'row_reorder': {'method': 'POST',
                                                 'payload_spec': {'as': 'order',
                                                                  'row_map': {'name': '{name}',
                                                                              'position': '{__rowOrder}'},
                                                                  'source': 'all'},
                                                 'target': 'http://example.com/reorder.json',
                                                 'type': 'api'}},
               'extensions': ['rowreorder'],
               'id': 'sortable_...',
               'info': False,
               'name': 'sortable_...',
               'options': {'row_id': 'id',
                           'row_reorder': {'data_src': '__rowOrder',
                                           'selector': 'td.reorder'}},
               'order': [[1, 'asc']],
               'ordering': True,
               'paging': False,
               'responsive': True,
               'searching': False}}


Selectable rows tables
----------------------

    >>> from pyams_zmi.interfaces.table import ISelectableRowsTable

    >>> class TestSelectableTable(Table):
    ...     prefix = 'selectable'
    ...     def setup_columns(self):
    ...         return [
    ...             add_column(self, CheckBoxColumn, 'checked', weight=1),
    ...             add_column(self, GetAttrColumn, 'title', header='Title', attr_name='title',
    ...                        weight=10)
    ...         ]

    >>> selectable = TestSelectableTable(container, request)
    >>> alsoProvides(selectable, ISelectableRowsTable)
    >>> selectable.update()
    >>> configuration = config.registry.queryMultiAdapter((selectable, request),
    ...                                                   IContentUIConfiguration)
    >>> configuration
    <pyams_zmi.ui.table.SelectableRowsTableContentUIConfiguration object at 0x...>
    >>> result = configuration.to_ui_config()
    >>> result['props']['select']
    {'style': 'multi', 'header_checkbox': True}
    >>> result['props']['columns'][1]
    {'width': '1%', 'select_checkbox': True, 'class_name': 'text-center'}
    >>> [row['selected_value'] for row in result['props']['data']]
    ['first', 'second']


Inner tables
------------

Inner tables are rendered as a card containing the table:

    >>> from pyams_zmi.interfaces.table import IInnerTable

    >>> @implementer(IInnerTable)
    ... class InnerTable:
    ...     icon_class = 'fa fa-table'
    ...     table_label = 'Inner table'
    ...     def __init__(self, table):
    ...         self.table = table

    >>> inner = InnerTable(table)
    >>> configuration = config.registry.queryMultiAdapter((inner, request), IContentUIConfiguration)
    >>> configuration
    <pyams_zmi.ui.table.InnerTableContentUIConfiguration object at 0x...>
    >>> result = configuration.to_ui_config()
    >>> result['component']
    'ui.card'
    >>> pprint({key: value for key, value in result['props'].items() if key != 'items'})
    {'class_name': 'fieldset-card', 'icon': 'fa6/FaTable', 'title': 'Inner table'}
    >>> [item['component'] for item in result['props']['items']]
    ['ui.div', 'ui.datatable']

Empty tables are not displayed, except if required:

    >>> empty_container = OrderedContainer()
    >>> empty_table = TestTable(empty_container, request)
    >>> empty_table.update()
    >>> inner = InnerTable(empty_table)
    >>> configuration = config.registry.queryMultiAdapter((inner, request), IContentUIConfiguration)
    >>> configuration.to_ui_config() is None
    True

    >>> empty_table.display_if_empty = True
    >>> result = configuration.to_ui_config()
    >>> result['props']['items'][-1]['props']['data']
    []


Columns configurations
----------------------

    >>> def get_column_config(column):
    ...     configuration = config.registry.queryMultiAdapter((column, request),
    ...                                                        ITableColumnUIConfiguration)
    ...     return list(configuration.get_column_config())

    >>> def new_column(class_, name, **kwargs):
    ...     return add_column(table, class_, name, id=f'table-{name}', **kwargs)

    >>> first, second = container['first'], container['second']

Content type columns are using object icon and hint:

    >>> from pyams_zmi.interfaces import IObjectHint, IObjectIcon
    >>> column = new_column(ContentTypeColumn, 'content_type')
    >>> pprint(get_column_config(column))
    [{'actions': [{'icon': '{__iconName::table-content_type}',
                   'title': '{__iconHint::table-content_type}'}],
      'width': '24px'}]
    >>> get_cell_content(first, column)
    {'__iconName::table-content_type': 'fa6/FaSquare', '__iconHint::table-content_type': None}

    >>> config.registry.registerAdapter(lambda context, request: 'fa fa-file',
    ...                                  (Item, IAdminLayer), IObjectIcon)
    >>> config.registry.registerAdapter(lambda context, request: 'Document',
    ...                                  (Item, IAdminLayer), IObjectHint)
    >>> get_cell_content(first, column)
    {'__iconName::table-content_type': 'fa6/FaFile', '__iconHint::table-content_type': 'Document'}

Icon columns are only displayed if visible:

    >>> column = new_column(IconColumn, 'icon', icon_class='fa fa-star', hint='Starred',
    ...                      checker=lambda item: item.visible)
    >>> pprint(get_column_config(column))
    [{'actions': [{'icon': '{__iconName::table-icon}',
                   'title': '{__iconHint::table-icon}'}],
      'width': '24px'}]
    >>> get_cell_content(first, column)
    {'__iconName::table-icon': 'fa6/FaStar', '__iconHint::table-icon': 'Starred'}
    >>> get_cell_content(second, column)
    {}

Action columns are opening their target in a modal, in the main content, or by redirection:

    >>> column = new_column(ActionColumn, 'action', icon_class='fa fa-pen', hint='Edit',
    ...                      href='properties.html')
    >>> pprint(get_column_config(column))
    [{'actions': [{'icon': '{__iconName::table-action}',
                   'method': '{__actionMethod::table-action}',
                   'target': '{__actionTarget::table-action}',
                   'title': '{__iconHint::table-action}',
                   'type': '{__actionType::table-action}'}],
      'data': None,
      'default_content': '',
      'width': '24px'}]
    >>> pprint(get_cell_content(first, column))
    {'__actionTarget::table-action': 'http://example.com/first/properties.html',
     '__actionType::table-action': 'modal',
     '__iconHint::table-action': 'Edit',
     '__iconName::table-action': 'fa6/FaPen'}

    >>> column.modal_target = False
    >>> column.target = '#content'
    >>> get_cell_content(first, column)['__actionType::table-action']
    'content'
    >>> column.target = None
    >>> get_cell_content(first, column)['__actionType::table-action']
    'redirect'

    >>> column.checker = False
    >>> get_cell_content(first, column)
    {}

Visibility columns are using an API call to switch attribute value:

    >>> column = new_column(VisibilityColumn, 'visible')
    >>> pprint(get_column_config(column))
    [{'actions': [{'class_name': '{__className::table-visible}',
                   'icon': '{__iconName::table-visible}',
                   'method': 'POST',
                   'payload': {'attribute_name': 'visible',
                               'object_name': '{name}'},
                   'target': '{__actionTarget::table-visible}',
                   'title': '{__iconHint::table-visible}',
                   'type': 'api'}],
      'data': None,
      'default_content': '',
      'width': '24px'}]
    >>> pprint(get_cell_content(first, column))
    {'__actionTarget::table-visible': 'http://example.com/switch-visible-item.json',
     '__className::table-visible': '',
     '__iconHint::table-visible': 'Click to show/hide item',
     '__iconName::table-visible': 'fa6/FaEye'}
    >>> pprint(get_cell_content(second, column))
    {'__actionTarget::table-visible': 'http://example.com/switch-visible-item.json',
     '__className::table-visible': 'text-danger opacity-50',
     '__iconHint::table-visible': 'Click to show/hide item',
     '__iconName::table-visible': 'fa6/FaEyeSlash'}

The action target is not provided if the item can't be updated:

    >>> column.checker = False
    >>> pprint(get_cell_content(first, column))
    {'__className::table-visible': '',
     '__iconHint::table-visible': 'Click to show/hide item',
     '__iconName::table-visible': 'fa6/FaEye'}

Reorder columns are providing a hidden column used to store rows order:

    >>> column = new_column(ReorderColumn, 'reorder')
    >>> pprint(get_column_config(column))
    [{'data': '__rowOrder',
      'orderable': True,
      'searchable': False,
      'visible': False},
     {'actions': [{'class_name': 'text-secondary',
                   'icon': '{__iconName::table-reorder}',
                   'title': '{__iconHint::table-reorder}'}],
      'class_name': 'reorder',
      'data': None,
      'default_content': '',
      'orderable': False,
      'searchable': False,
      'width': '32px'}]
    >>> pprint(get_cell_content(second, column))
    {'__iconHint::table-reorder': 'Drag to reorder rows',
     '__iconName::table-reorder': 'fa6/FaGripVertical',
     '__rowOrder': 1,
     'name': 'second'}

    >>> column.permission = 'manage'
    >>> request.has_permission = lambda permission, context=None: False
    >>> get_column_config(column)
    []
    >>> del request.has_permission

Check box columns are providing selected values:

    >>> column = new_column(CheckBoxColumn, 'checked')
    >>> get_column_config(column)
    [{'width': '1%', 'select_checkbox': True, 'class_name': 'text-center'}]
    >>> get_cell_content(first, column)
    {'selected_value': 'first'}

Trash columns are requiring a confirmation:

    >>> column = new_column(TrashColumn, 'trash')
    >>> pprint(get_column_config(column))
    [{'actions': [{'confirm': {'cancel_label': 'Cancel',
                               'message': 'This deletion is permanent, deleted '
                                          "item can't be restored.\n"
                                          'Do you confirm?',
                               'ok_label': 'Delete item',
                               'title': 'Confirm deletion'},
                   'icon': '{__iconName::table-trash}',
                   'method': 'POST',
                   'payload': {'object_name': '{name}'},
                   'target': '{__actionTarget::table-trash}',
                   'title': '{__iconHint::table-trash}',
                   'type': 'api'}],
      'data': None,
      'default_content': '',
      'width': '24px'}]
    >>> pprint(get_cell_content(first, column))
    {'__actionTarget::table-trash': 'http://example.com/delete-element.json',
     '__iconHint::table-trash': 'Delete element',
     '__iconName::table-trash': 'fa6/FaTrashCan',
     'name': 'first'}

    >>> column.checker = False
    >>> pprint(get_cell_content(first, column))
    {'__iconHint::table-trash': 'Delete element',
     '__iconName::table-trash': 'fa6/FaTrashCan',
     'name': 'first'}
    >>> column.permission = 'manage'
    >>> request.has_permission = lambda permission, context=None: False
    >>> get_cell_content(first, column)
    {}
    >>> del request.has_permission

    >>> column = new_column(TrashColumn, 'trash',
    ...                      object_data={'ams-delete-target': 'remove.json'})
    >>> get_cell_content(first, column)['__actionTarget::table-trash']
    'http://example.com/remove.json'

Table actions columns are rendered as dropdown menus; actions are provided by a
"pyams.table_actions" viewlet manager:

    >>> column = new_column(TableActionsColumn, 'actions')
    >>> pprint(get_column_config(column))
    [{'actionsField': '__actions::table-actions',
      'data': None,
      'default_content': '',
      'display': 'dropdown',
      'label': '{__menuLabel::table-actions}'}]
    >>> get_cell_content(first, column)
    {}

    >>> from pyams_skin.interfaces.viewlet import IMenuDivider
    >>> from pyams_viewlet.interfaces import IViewletManager

    >>> class Menu:
    ...     def __init__(self, label, href, modal_target=True):
    ...         self.label = label
    ...         self.href = href
    ...         self.modal_target = modal_target
    ...     def get_href(self):
    ...         return self.href

    >>> @implementer(IMenuDivider)
    ... class Divider:
    ...     pass

    >>> class ActionsMenu:
    ...     label = 'Actions'
    ...     def __init__(self, context, request, view):
    ...         self.viewlets = []
    ...     def update(self):
    ...         self.viewlets = [Menu('Edit', 'edit.html'), Divider(),
    ...                           Menu('View', 'view.html', modal_target=False)]
    >>> config.registry.registerAdapter(ActionsMenu, (Item, IAdminLayer, TestTable),
    ...                                  IViewletManager, name='pyams.table_actions')

    >>> pprint(get_cell_content(first, column))
    {'__actions::table-actions': [{'label': 'Edit',
                                   'target': 'edit.html',
                                   'type': 'modal'},
                                  {'label': '--'},
                                  {'label': 'View',
                                   'target': 'view.html',
                                   'type': 'redirect'}],
     '__menuLabel::table-actions': 'Actions',
     'name': 'first'}


Tests cleanup:

    >>> tearDown()
