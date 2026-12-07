===========================
PyAMS_zmi.ui.viewlet module
===========================

This module provides the generic UI configuration of viewlet managers.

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

    >>> from pyramid.interfaces import IRequest
    >>> from zope.interface import implementer
    >>> from myams_js.interfaces import IContentUIConfiguration, IUIConfiguration
    >>> from myams_js.ui import UIComponentConfigurator
    >>> from pyams_viewlet.interfaces import IViewletManager

    >>> request = DummyRequest()

    >>> @implementer(IViewletManager)
    ... class ViewletManager:
    ...     def __init__(self, viewlets):
    ...         self.viewlets = viewlets

An empty viewlet manager doesn't provide any configuration:

    >>> manager = ViewletManager([])
    >>> configuration = config.registry.queryMultiAdapter((manager, request), IUIConfiguration)
    >>> configuration
    <pyams_zmi.ui.viewlet.ViewletManagerUIConfiguration object at 0x...>
    >>> configuration.to_ui_config() is None
    True

Viewlets configurations are provided by *IUIConfiguration* or *IContentUIConfiguration*
adapters; viewlets without configuration, or with an empty configuration, are ignored, and
generators can be used to provide several configurations:

    >>> class UIViewlet:
    ...     """Viewlet with UI configuration"""
    >>> class ContentViewlet:
    ...     """Viewlet with content UI configuration"""
    >>> class EmptyViewlet:
    ...     """Viewlet with empty UI configuration"""
    >>> class MultipleViewlet:
    ...     """Viewlet with several UI configurations"""
    >>> class UnknownViewlet:
    ...     """Viewlet without UI configuration"""

    >>> class UIViewletConfiguration(UIComponentConfigurator):
    ...     def to_ui_config(self, **kwargs):
    ...         return {'component': 'ui.viewlet'}
    >>> class ContentViewletConfiguration(UIComponentConfigurator):
    ...     def to_ui_config(self, **kwargs):
    ...         return {'component': 'ui.content'}
    >>> class EmptyViewletConfiguration(UIComponentConfigurator):
    ...     def to_ui_config(self, **kwargs):
    ...         return {}
    >>> class MultipleViewletConfiguration(UIComponentConfigurator):
    ...     def to_ui_config(self, **kwargs):
    ...         yield {'component': 'ui.first'}
    ...         yield {}
    ...         yield {'component': 'ui.second'}

    >>> config.registry.registerAdapter(UIViewletConfiguration,
    ...                                 (UIViewlet, IRequest), IUIConfiguration)
    >>> config.registry.registerAdapter(ContentViewletConfiguration,
    ...                                 (ContentViewlet, IRequest), IContentUIConfiguration)
    >>> config.registry.registerAdapter(EmptyViewletConfiguration,
    ...                                 (EmptyViewlet, IRequest), IUIConfiguration)
    >>> config.registry.registerAdapter(MultipleViewletConfiguration,
    ...                                 (MultipleViewlet, IRequest), IUIConfiguration)

    >>> manager = ViewletManager([UIViewlet(), ContentViewlet(), EmptyViewlet(),
    ...                           MultipleViewlet(), UnknownViewlet()])
    >>> configuration = config.registry.queryMultiAdapter((manager, request), IUIConfiguration)
    >>> pprint(configuration.to_ui_config())
    {'component': 'ui.div',
     'props': {'bare': True,
               'content': [{'component': 'ui.viewlet'},
                           {'component': 'ui.content'},
                           {'component': 'ui.first'},
                           {'component': 'ui.second'}]}}


Tests cleanup:

    >>> tearDown()
