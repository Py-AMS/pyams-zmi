========================
PyAMS_zmi.ui.view module
========================

This module provides UI configurations for table views, multiple tables views and composite
views.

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
    >>> from pyams_zmi import includeme as include_zmi
    >>> include_zmi(config)

    >>> from zope.i18n.locales import locales
    >>> from zope.interface import Interface, alsoProvides, implementer
    >>> from zope.schema import Bool, TextLine
    >>> from zope.schema.fieldproperty import FieldProperty
    >>> from myams_js.interfaces import IUIConfiguration

    >>> from zope.i18n.locales import locales
    >>> from zope.interface import Interface, alsoProvides, implementer
    >>> from myams_js.interfaces import IContentUIConfiguration, IUIConfiguration
    >>> from myams_js.ui import UIComponentConfigurator
    >>> from pyams_zmi.interfaces import IAdminLayer, ICompositeAdminView
    >>> from pyams_zmi.interfaces.table import IMultipleTableView, ITableAdminView

    >>> class Content:
    ...     __name__ = ''
    ...     __parent__ = None

    >>> content = Content()
    >>> request = DummyRequest(context=content)
    >>> request.locale = locales.getLocale('en')
    >>> alsoProvides(request, IAdminLayer)

Tables content is provided by an *IContentUIConfiguration* adapter, which is registered for
the table:

    >>> class Table:
    ...     def __init__(self, label):
    ...         self.label = label

    >>> class TableContentUIConfiguration(UIComponentConfigurator):
    ...     def to_ui_config(self, **kwargs):
    ...         return {'component': 'table', 'props': {'label': self.context.label, **kwargs}}
    >>> config.registry.registerAdapter(TableContentUIConfiguration, (Table, IAdminLayer),
    ...                                 IContentUIConfiguration)


Table views
-----------

Table views are rendered as cards, using the table label as title:

    >>> @implementer(ITableAdminView)
    ... class TableView:
    ...     title = 'View title'
    ...     table_label = 'Table label'
    ...     def __init__(self, context, request, table=None):
    ...         self.context = context
    ...         self.request = request
    ...         self.table = table

    >>> view = TableView(content, request, Table('Main table'))
    >>> request.context = view

    >>> configuration = config.registry.queryMultiAdapter((view, request), IUIConfiguration)
    >>> configuration
    <pyams_zmi.ui.view.InnerTableUIConfiguration object at 0x...>

    >>> card = configuration.to_ui_config()['content'][-1]
    >>> card['component'], card['props']['title']
    ('ui.card', 'Table label')
    >>> card['children']
    [{'component': 'table', 'props': {'label': 'Main table'}}]

Table view content configuration is delegated to the table:

    >>> content_config = config.registry.queryMultiAdapter((view, request),
    ...                                                    IContentUIConfiguration)
    >>> content_config
    <pyams_zmi.ui.view.TableViewContentUIConfiguration object at 0x...>
    >>> content_config.to_ui_config(sortable=True)
    {'component': 'table', 'props': {'label': 'Main table', 'sortable': True}}

An empty list is returned if the table doesn't provide any content configuration:

    >>> view = TableView(content, request, object())
    >>> config.registry.queryMultiAdapter((view, request), IContentUIConfiguration).to_ui_config()
    []


Multiple tables views
---------------------

Multiple tables views are rendered as a card containing all inner tables views:

    >>> @implementer(IMultipleTableView)
    ... class MultipleTableView:
    ...     title = 'Multiple tables'
    ...     table_label = None
    ...     def __init__(self, context, request, tables):
    ...         self.context = context
    ...         self.request = request
    ...         self.tables = tables

    >>> view = MultipleTableView(content, request, [
    ...     TableView(content, request, Table('First table')),
    ...     object(),
    ...     TableView(content, request, Table('Second table'))
    ... ])
    >>> request.context = view

    >>> configuration = config.registry.queryMultiAdapter((view, request), IUIConfiguration)
    >>> configuration
    <pyams_zmi.ui.view.MultipleTableUIConfiguration object at 0x...>

The view title is used if no table label is defined:

    >>> card = configuration.to_ui_config()['content'][-1]
    >>> card['props']['title']
    'Multiple tables'
    >>> pprint(card['children'])
    [{'component': 'table', 'props': {'label': 'First table'}},
     {'component': 'table', 'props': {'label': 'Second table'}}]

    >>> view.table_label = 'Tables label'
    >>> configuration.to_ui_config()['content'][-1]['props']['title']
    'Tables label'


Composite views
---------------

Composite views are rendered as a card containing all inner views:

    >>> class InnerView:
    ...     def __init__(self, name):
    ...         self.name = name

    >>> class InnerViewContentUIConfiguration(UIComponentConfigurator):
    ...     def to_ui_config(self, **kwargs):
    ...         if self.context.name is None:
    ...             return None
    ...         return {'component': 'ui.html', 'props': {'html': self.context.name}}
    >>> config.registry.registerAdapter(InnerViewContentUIConfiguration,
    ...                                 (InnerView, IAdminLayer), IContentUIConfiguration)

    >>> @implementer(ICompositeAdminView)
    ... class CompositeView:
    ...     title = 'Composite view'
    ...     def __init__(self, context, request, views):
    ...         self.context = context
    ...         self.request = request
    ...         self.views = views

Inner views without configuration, or with an empty configuration, are ignored:

    >>> view = CompositeView(content, request, [InnerView('First view'), object(),
    ...                                         InnerView(None), InnerView('Second view')])
    >>> request.context = view

    >>> configuration = config.registry.queryMultiAdapter((view, request), IUIConfiguration)
    >>> configuration
    <pyams_zmi.ui.view.CompositeAdminViewUIConfiguration object at 0x...>

    >>> card = configuration.to_ui_config()['content'][-1]
    >>> card['props']['title']
    'Composite view'
    >>> pprint(card['children'])
    [{'component': 'ui.html', 'props': {'html': 'First view'}},
     {'component': 'ui.html', 'props': {'html': 'Second view'}}]


Tests cleanup:

    >>> tearDown()
