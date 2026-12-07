#
# Copyright (c) 2015-2020 Thierry Florac <tflorac AT ulthar.net>
# All Rights Reserved.
#
# This software is subject to the provisions of the Zope Public License,
# Version 2.1 (ZPL).  A copy of the ZPL should accompany this distribution.
# THIS SOFTWARE IS PROVIDED "AS IS" AND ANY AND ALL EXPRESS OR IMPLIED
# WARRANTIES ARE DISCLAIMED, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
# WARRANTIES OF TITLE, MERCHANTABILITY, AGAINST INFRINGEMENT, AND FITNESS
# FOR A PARTICULAR PURPOSE.
#

"""PyAMS_zmi.helper.container module

This module provides container-related helpers to delete elements or update elements
attributes.
"""

from pyramid.httpexceptions import HTTPForbidden, HTTPInternalServerError

from pyams_layer.skin import apply_skin
from pyams_security.permission import get_edit_permission
from pyams_utils.traversing import get_parent
from pyams_zmi.helper.event import get_json_table_row_delete_event, get_json_table_row_refresh_event
from pyams_zmi.skin import AdminSkin

__docformat__ = 'restructuredtext'

from pyams_zmi import _


def delete_container_element(request,
                             container_factory=None,
                             ignore_permission=False,
                             *,
                             table_factory=None,
                             parent_intf=None,
                             parent=None,
                             get_element=False):
    """Delete container element

    This view is not strictly protected, but:
    - either the function is called from another protected view
    - either the view is checking edit permission from context adapter; if permission can't be
      found, an internal server error is raised!
    If the function is called from another unprotected view with 'ignore_permission=True',
    it's a configuration error.

    :param request: the current request
    :param container_factory: adapter interface or factory which may be used to access required
        container values
    :param ignore_permission: if False, container's edit permission is checked and an exception is
        raised if request doesn't have required permission; otherwise, no permission is checked.
        This argument should be set to True only when the function is called from another view
        which already checked required permission.
    :param table_factory:  if not None, should be the interface defining the table to use to render
        removed row
    :param parent_intf: if not None, should be the interface to use to find the table context in
        parents hierarchy
    :param parent: if not None, should be the table context to use to render removed row
    :param get_element: if True, the function returns a tuple with the container, the removed element
        and the request response; otherwise, only the response is returned.
    """
    translate = request.localizer.translate
    # Get object name to be removed
    name = request.get_param('objectName')
    if not name:
        return {
            'status': 'error',
            '@myams.message': translate(_("No provided object_name argument!"))
        }
    # Check container factory
    container = request.context
    if container_factory is not None:
        container = container_factory(container)
    # Check container
    if name not in container:
        return {
            'status': 'error',
            '@myams.message': translate(_("Given element name doesn't exist!"))
        }
    # Check permission
    element = container[name]
    if not ignore_permission:
        permission = get_edit_permission(request, element, action='delete')
        if permission is None:
            raise HTTPInternalServerError("Missing permission definition!")
        if not request.has_permission(permission, context=element):
            raise HTTPForbidden()
    # Prepare result data
    event = None
    if table_factory is not None:
        apply_skin(request, AdminSkin)
        if parent is None:
            parent = get_parent(container, parent_intf) if parent_intf is not None else container
        event = get_json_table_row_delete_event(parent, request, table_factory, element)
    # Delete element
    del container[name]
    # Handle result
    result = {
        'status': 'success',
        '@myams.message': translate(_("Element was deleted successfully."))
    }
    if event is not None:
        result.setdefault('@myams.events', []).append(event)
    return (container, element, result) if get_element else result


def switch_element_attribute(request,
                             container_factory=None,
                             ignore_permission=False,
                             *,
                             table_factory=None,
                             parent_intf=None):
    """Switch attribute of a container element

    This view is not strictly protected, but:
    - either the function is called from another protected view
    - either the view is checking edit permission from context adapter; if permission can't be
      found, an internal server error is raised!
    If the function is called from another unprotected view with 'ignore_permission=True',
    it's a configuration error.

    :param request: the current request
    :param container_factory: adapter interface or factory which may be used to access required
        container values
    :param ignore_permission: if False, container's edit permission is checked and an exception is
        raised if request doesn't have required permission; otherwise, no permission is checked.
        This argument should be set to True only when the function is called from another view
        which already checked required permission.
    :param table_factory: if not None, should be the interface defining the table to use to render
        updated row
    :param parent_intf: if not None, should be the interface to use to find the table context in
        parents hierarchy
    """
    translate = request.localizer.translate
    # Get object name to be removed
    name = request.get_param('objectName')
    if not name:
        return {
            'status': 'error',
            '@myams.message': translate(_("No provided object_name argument!"))
        }
    attribute = request.get_param('attributeName')
    if not attribute:
        return {
            'status': 'error',
            '@myams.message': translate(_("No provided attribute name!"))
        }
    # Check container factory
    container = request.context
    if container_factory is not None:
        container = container_factory(container)
    # Check container
    if name not in container:
        return {
            'status': 'error',
            '@myams.message': translate(_("Given element name doesn't exist!"))
        }
    # Check permission
    context = container[name]
    if not ignore_permission:
        permission = get_edit_permission(request, context)
        if permission is None:
            raise HTTPInternalServerError("Missing permission definition!")
        if not request.has_permission(permission, context=context):
            raise HTTPForbidden()
    # Update element
    print(f' >>> Switching attribute {attribute} of {context} to {not getattr(context, attribute)}')
    setattr(context, attribute, not getattr(context, attribute))
    print(f' <<< Attribute {attribute} of {context} is now {getattr(context, attribute)}')
    # Handle result
    result = {
        'status': 'success',
        '@myams.message': translate(_("Element was updated successfully."))
    }
    if table_factory is not None:
        apply_skin(request, AdminSkin)
        parent = get_parent(container, parent_intf) if parent_intf is not None else container
        result.setdefault('@myams.events', []).append(
            get_json_table_row_refresh_event(parent, request, table_factory, context)
        )
    return result
