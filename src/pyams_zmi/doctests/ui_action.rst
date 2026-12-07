==========================
PyAMS_zmi.ui.action module
==========================

This module provides UI configurations for context actions, which are generally displayed
as buttons in the management interface.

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

    >>> from zope.interface import implementer, alsoProvides
    >>> from myams_js.interfaces import IUIConfiguration
    >>> from pyams_skin.interfaces.viewlet import IContextAction, IContextActionsViewletManager
    >>> from pyams_zmi.interfaces import IAdminLayer

    >>> request = DummyRequest()
    >>> alsoProvides(request, IAdminLayer)


Context actions
---------------

    >>> @implementer(IContextAction)
    ... class ContextAction:
    ...     label = 'Edit'
    ...     hint = 'Edit content'
    ...     status = 'primary'
    ...     css_class = 'btn-sm'
    ...     icon_class = 'fas fa-edit'
    ...     modal_target = True
    ...     target = None
    ...     href = '#edit.html'
    ...     def get_href(self):
    ...         return self.href

    >>> action = ContextAction()
    >>> configuration = config.registry.queryMultiAdapter((action, request), IUIConfiguration)
    >>> configuration
    <pyams_zmi.ui.action.ContextActionUIConfiguration object at 0x...>

Anchors are converted to relative paths:

    >>> pprint(configuration.to_ui_config())
    {'component': 'ui.button',
     'props': {'action': {'open_in_new_tab': False,
                          'signed_url_endpoint': None,
                          'target': '/edit.html',
                          'type': 'modal'},
               'class_name': 'btn-sm',
               'icon': 'fa6/FaEdit',
               'title': 'Edit',
               'tooltip': 'Edit content',
               'variant': 'primary'}}

Non-modal actions are redirections, which can be opened in a new tab; some actions may also
require a secured token:

    >>> action.label = None
    >>> action.hint = None
    >>> action.modal_target = False
    >>> action.target = '_blank'
    >>> action.href = 'http://example.com/download'
    >>> action.require_secured_token = True
    >>> pprint(configuration.to_ui_config())
    {'component': 'ui.button',
     'props': {'action': {'open_in_new_tab': True,
                          'signed_url_endpoint': 'http://example.com/download/get-secured-token.json',
                          'target': 'http://example.com/download',
                          'type': 'redirect'},
               'class_name': 'btn-sm',
               'icon': 'fa6/FaEdit',
               'title': None,
               'tooltip': None,
               'variant': 'primary'}}


Context actions viewlet manager
-------------------------------

The context actions viewlet manager is rendered as a buttons group:

    >>> @implementer(IContextActionsViewletManager)
    ... class ContextActionsViewletManager:
    ...     viewlets = [action]

    >>> manager = ContextActionsViewletManager()
    >>> configuration = config.registry.queryMultiAdapter((manager, request), IUIConfiguration)
    >>> configuration
    <pyams_zmi.ui.action.ContextActionsViewletManagerUIConfiguration object at 0x...>
    >>> result = configuration.to_ui_config()
    >>> result['component']
    'ui.button-group'
    >>> result['props']['items'] == [action]
    True


Navigation events
-----------------

The *get_json_navigation_event* function is used to build navigation events which can be
returned by AJAX views:

    >>> from pyams_zmi.ui.action import get_json_navigation_event

    >>> pprint(get_json_navigation_event('reload'))
    {'payload': {'action': {'type': 'reload'}}, 'type': 'navigation:action'}

    >>> pprint(get_json_navigation_event('redirect', target='/admin'))
    {'payload': {'action': {'target': '/admin', 'type': 'redirect'}},
     'type': 'navigation:action'}


Tests cleanup:

    >>> tearDown()
