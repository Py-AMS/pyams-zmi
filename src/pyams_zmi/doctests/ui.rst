========================
PyAMS_zmi.ui base module
========================

The *pyams_zmi.ui* package provides adapters which are used to convert management interface
views and components to JSON configurations, which are then rendered by the MyAMS UI
client application.

This base module provides UI configurations for administration views and inner pages.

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

    >>> from zope.interface import alsoProvides, implementer
    >>> from myams_js.interfaces import IContentUIConfiguration, IUIConfiguration
    >>> from pyams_zmi.interfaces import IAdminLayer, IAdminView, IPageTitle

    >>> request = DummyRequest()
    >>> alsoProvides(request, IAdminLayer)


Admin views UI configuration
----------------------------

Any administration view is adapted to a base UI configuration, which defines the main page
layout:

    >>> class Content:
    ...     """Dummy content class"""

    >>> @implementer(IAdminView)
    ... class AdminView:
    ...     def __init__(self, context, request):
    ...         self.context = context
    ...         self.request = request

    >>> content = Content()
    >>> view = AdminView(content, request)
    >>> request.context = view
    >>> request.view_name = 'admin'

    >>> configuration = config.registry.queryMultiAdapter((view, request), IUIConfiguration)
    >>> configuration
    <pyams_zmi.ui.AdminViewUIConfiguration object at 0x...>
    >>> result = configuration.to_ui_config()
    >>> result['id'], result['title']
    ('admin', '--')
    >>> sorted(result['layout'].keys())
    ['content_container_id', 'sidebar', 'type']
    >>> result['layout']['type'], result['layout']['content_container_id']
    ('sidebar', 'main-content')
    >>> result['layout']['sidebar'][0]['component']
    'nav.sidebar'

Page title is provided by an *IPageTitle* multi-adapter, if any:

    >>> config.registry.registerAdapter(lambda context, request, view: 'My page title',
    ...                                 (Content, IAdminLayer, AdminView), IPageTitle)
    >>> configuration.to_ui_config()['title']
    'My page title'

A *HTTPForbidden* exception is raised if the request doesn't have the permission to view
the system management interface:

    >>> from pyramid.authorization import ACLHelper
    >>> class DenyAllSecurityPolicy:
    ...     def permits(self, request, context, permission):
    ...         return ACLHelper().permits(context, [], permission)
    ...     def authenticated_userid(self, request):
    ...         return None
    ...     def identity(self, request):
    ...         return None
    >>> config.set_security_policy(DenyAllSecurityPolicy())
    >>> configuration.to_ui_config()
    Traceback (most recent call last):
    ...
    pyramid.httpexceptions.HTTPForbidden: Access was denied to this resource.
    >>> config.set_security_policy(None)


Inner pages UI configuration
----------------------------

Inner pages are using a card component, which contains the main view content:

    >>> from pyams_skin.interfaces.view import IInnerPage

    >>> @implementer(IInnerPage)
    ... class InnerPage:
    ...     title = 'Inner page title'
    ...     def __init__(self, context, request):
    ...         self.context = context
    ...         self.request = request

    >>> page = InnerPage(content, request)
    >>> configuration = config.registry.queryMultiAdapter((page, request), IUIConfiguration)
    >>> configuration
    <pyams_zmi.ui.InnerPageUIConfiguration object at 0x...>
    >>> result = configuration.to_ui_config()
    >>> [item['component'] for item in result['content']]
    ['ui.html', 'ui.card']

The first item is the rendered page header, while the main card is using the view title; a
card toolbar is provided by the *pyams.toolbar* content provider:

    >>> card = result['content'][-1]
    >>> card.props.title
    'Inner page title'
    >>> [item['component'] for item in card.props.toolbar]
    ['ui.div']
    >>> card.children
    []

Main card content is provided by an *IContentUIConfiguration* adapter:

    >>> from myams_js.ui import UIComponentConfigurator
    >>> class InnerPageContentUIConfiguration(UIComponentConfigurator):
    ...     def to_ui_config(self, **kwargs):
    ...         return {'component': 'ui.html', 'props': {'html': '<p>Content</p>'}}
    >>> config.registry.registerAdapter(InnerPageContentUIConfiguration,
    ...                                 (InnerPage, IAdminLayer), IContentUIConfiguration)

    >>> card = configuration.to_ui_config()['content'][-1]
    >>> card.children
    [{'component': 'ui.html', 'props': {'html': '<p>Content</p>'}}]

If the page has a *back_url* attribute, a backward icon is added to the card header:

    >>> 'prefix' in card.props
    False
    >>> page.back_url = 'http://example.com/admin'
    >>> card = configuration.to_ui_config()['content'][-1]
    >>> pprint(card.props.prefix)
    [{'component': 'ui.icon',
      'props': {'action': {'target': 'http://example.com/admin', 'type': 'redirect'},
                'className': 'text-primary',
                'name': 'fa6/FaBackward',
                'size': '1.5em',
                'title': 'Back to parent page'}}]

An empty back URL redirects to the management interface root:

    >>> page.back_url = None
    >>> card = configuration.to_ui_config()['content'][-1]
    >>> card.props.prefix[0]['props']['action']['target']
    '/admin'

Missing title is replaced by a default value:

    >>> page.title = None
    >>> configuration.to_ui_config()['content'][-1].props.title
    '--'

Content providers arguments can be static values or callables, which receive the view as
argument; unknown content providers are ignored:

    >>> configuration.get_content_providers([], {
    ...     'pyams.missing': {
    ...         'context': lambda view: view.context,
    ...         'rendered': False
    ...     }
    ... }, page, request)
    []


Tests cleanup:

    >>> tearDown()
