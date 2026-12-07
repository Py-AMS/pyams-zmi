==============================
PyAMS_zmi.ui.breadcrumb module
==============================

This module provides the UI configuration of breadcrumbs content provider.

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

    >>> from zope.interface import alsoProvides
    >>> from myams_js.interfaces import IUIConfiguration
    >>> from pyams_skin.viewlet.breadcrumb import BreadcrumbsContentProvider
    >>> from pyams_zmi.interfaces import IAdminLayer

    >>> request = DummyRequest()
    >>> alsoProvides(request, IAdminLayer)

    >>> class BreadcrumbItem:
    ...     def __init__(self, label, view_name=None):
    ...         self.label = label
    ...         self.view_name = view_name
    ...     def get_href(self):
    ...         return f'http://example.com/{self.view_name}'

    >>> class Breadcrumbs(BreadcrumbsContentProvider):
    ...     items = [
    ...         BreadcrumbItem('Home'),
    ...         BreadcrumbItem('Admin', 'admin')
    ...     ]

    >>> class View:
    ...     """Dummy view class"""

    >>> view = View()
    >>> provider = Breadcrumbs(object(), request, view)

Items without view name are not clickable:

    >>> configuration = config.registry.queryMultiAdapter((provider, request), IUIConfiguration)
    >>> configuration
    <pyams_zmi.ui.breadcrumb.BreadcrumbsUIConfiguration object at 0x...>
    >>> pprint(configuration.to_ui_config())
    {'component': 'nav.breadcrumb',
     'props': {'items': [{'label': 'Home'},
                         {'action': {'target': 'http://example.com/admin',
                                     'type': 'redirect'},
                          'label': 'Admin'}]}}

Breadcrumbs are not displayed in modal pages:

    >>> from pyams_skin.interfaces.view import IModalPage
    >>> alsoProvides(view, IModalPage)
    >>> config.registry.queryMultiAdapter((provider, request), IUIConfiguration) is None
    True


Tests cleanup:

    >>> tearDown()
