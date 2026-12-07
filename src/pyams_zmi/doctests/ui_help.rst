========================
PyAMS_zmi.ui.help module
========================

This module provides the UI configuration of alert messages, which are used to display
help messages into management interface.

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
    >>> from myams_js.interfaces import IContentUIConfiguration, IUIConfiguration
    >>> from pyams_skin.interfaces.viewlet import IAlertMessage
    >>> from pyams_zmi.interfaces import IAdminLayer

    >>> request = DummyRequest()
    >>> alsoProvides(request, IAdminLayer)

    >>> @implementer(IAlertMessage)
    ... class AlertMessage:
    ...     def render(self):
    ...         return '<div class="alert alert-info">Help message</div>'

    >>> message = AlertMessage()

Alert messages are rendered as raw HTML, and the same adapter is registered for UI and content
UI configurations:

    >>> configuration = config.registry.queryMultiAdapter((message, request), IUIConfiguration)
    >>> configuration
    <pyams_zmi.ui.help.AlertMessageUIConfiguration object at 0x...>
    >>> configuration.to_ui_config()
    {'component': 'ui.html', 'props': {'html': '<div class="alert alert-info">Help message</div>'}}

    >>> configuration = config.registry.queryMultiAdapter((message, request), IContentUIConfiguration)
    >>> configuration
    <pyams_zmi.ui.help.AlertMessageUIConfiguration object at 0x...>
    >>> configuration.to_ui_config()
    {'component': 'ui.html', 'props': {'html': '<div class="alert alert-info">Help message</div>'}}


Tests cleanup:

    >>> tearDown()
