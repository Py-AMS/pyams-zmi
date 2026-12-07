========================
PyAMS_zmi.ui.menu module
========================

This module provides UI configurations for dropdown menus and menu items.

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
    >>> from pyams_skin.interfaces.viewlet import IDropdownMenu, IDropdownMenuItem, IMenuDivider, IMenuItem
    >>> from pyams_zmi.interfaces import IAdminLayer

    >>> request = DummyRequest()
    >>> alsoProvides(request, IAdminLayer)


Menu items
----------

    >>> class Content:
    ...     __name__ = ''
    ...     __parent__ = None

    >>> @implementer(IMenuItem)
    ... class MenuItem:
    ...     context = Content()
    ...     label = 'Properties'
    ...     sub_label = 'Edit properties'
    ...     icon_class = 'fas fa-edit'
    ...     modal_target = True
    ...     href = '#properties.html'
    ...     def get_href(self):
    ...         return self.href

    >>> item = MenuItem()
    >>> configuration = config.registry.queryMultiAdapter((item, request), IUIConfiguration)
    >>> configuration
    <pyams_zmi.ui.menu.MenuItemUIConfiguration object at 0x...>

Anchors are converted to absolute URLs based on menu item context:

    >>> result = configuration.to_ui_config()
    >>> result.component
    'ui.dropdown-option'
    >>> result.props.label, result.props.sub_label, result.props.icon
    ('Properties', 'Edit properties', 'fa6/FaEdit')
    >>> pprint(dict(result.props.action))
    {'target': 'http://example.com/properties.html', 'type': 'modal'}

    >>> item.modal_target = False
    >>> item.href = 'http://example.com/admin'
    >>> pprint(dict(configuration.to_ui_config().props.action))
    {'target': 'http://example.com/admin', 'type': 'redirect'}


Dropdown menu items
-------------------

Dropdown menu items can define custom actions:

    >>> @implementer(IDropdownMenuItem)
    ... class DropdownMenuItem:
    ...     label = 'Delete'
    ...     sub_label = 'Remove item'
    ...     icon_class = 'fa-trash'
    ...     action_type = 'api'
    ...     action_method = 'POST'
    ...     action_target = 'http://example.com/delete.json'
    ...     action_payload = {'name': 'item'}

    >>> dropdown_item = DropdownMenuItem()
    >>> configuration = config.registry.queryMultiAdapter((dropdown_item, request), IUIConfiguration)
    >>> configuration
    <pyams_zmi.ui.menu.DropdownMenuItemUIConfiguration object at 0x...>
    >>> result = configuration.to_ui_config()
    >>> result.component
    'ui.dropdown-option'
    >>> result.props.label, result.props.sub_label, result.props.icon
    ('Delete', 'Remove item', 'fa6/FaTrash')
    >>> result.props.action == {
    ...     'type': 'api',
    ...     'method': 'POST',
    ...     'target': 'http://example.com/delete.json',
    ...     'payload': {'name': 'item'}
    ... }
    True


Menu dividers
-------------

    >>> @implementer(IMenuDivider)
    ... class MenuDivider:
    ...     """Menu divider"""

    >>> divider = MenuDivider()
    >>> configuration = config.registry.queryMultiAdapter((divider, request), IUIConfiguration)
    >>> configuration
    <pyams_zmi.ui.menu.MenuDividerUIConfiguration object at 0x...>
    >>> configuration.to_ui_config()
    {'component': 'ui.dropdown-divider'}


Dropdown menus
--------------

Dropdown menus configurations include the configuration of all their items:

    >>> @implementer(IDropdownMenu)
    ... class DropdownMenu:
    ...     label = 'Actions'
    ...     hint = 'Available actions'
    ...     status = 'light'
    ...     css_class = 'btn-sm'
    ...     icon_class = None
    ...     viewlets = [item, divider, dropdown_item]

    >>> menu = DropdownMenu()
    >>> configuration = config.registry.queryMultiAdapter((menu, request), IUIConfiguration)
    >>> configuration
    <pyams_zmi.ui.menu.DropdownMenuUIConfiguration object at 0x...>
    >>> result = configuration.to_ui_config()
    >>> result.component
    'ui.dropdown-menu'
    >>> result.props.label, result.props.tooltip, result.props.variant, result.props.class_name
    ('Actions', 'Available actions', 'light', 'btn-sm')
    >>> result.props.icon is None
    True
    >>> [item['component'] for item in result.props['items']]
    ['ui.dropdown-option', 'ui.dropdown-divider', 'ui.dropdown-option']

Label and hint are optional:

    >>> menu.label = None
    >>> del DropdownMenu.hint
    >>> result = configuration.to_ui_config()
    >>> result.props.label is None, result.props.tooltip is None
    (True, True)


Tests cleanup:

    >>> tearDown()
