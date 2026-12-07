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

"""PyAMS_zmi.helper.event module

This module provides a few set of helpers which can be used to render JSON results which
can be used by MyAMS to refresh elements.
"""

from datetime import datetime, timezone

from pyramid.interfaces import IRequest
from zope.component import getMultiAdapter
from zope.dublincore.interfaces import IZopeDublinCore
from zope.interface import alsoProvides

from myams_js.interfaces import IContentUIConfiguration, IUIConfiguration
from pyams_form.form import get_form_id
from pyams_form.interfaces.form import IContextAware, IForm, IFormAware
from pyams_form.interfaces.widget import IFieldWidget
from pyams_form.util import expand_prefix
from pyams_table.interfaces import ITable
from pyams_utils.dict import camel_dict
from pyams_utils.factory import create_object
from pyams_utils.url import absolute_url
from pyams_zmi.table import get_table_id
from pyams_zmi.ui.table import get_row_data

__docformat__ = 'restructuredtext'


#
# Image refresh event helper
#

def get_json_image_refresh_event(image, request, previous_src=None):
    """Get image refresh event settings"""
    dc = IZopeDublinCore(image, None)  # pylint: disable=invalid-name
    if dc is None:
        timestamp = datetime.now(timezone.utc).timestamp()
    else:
        timestamp = dc.modified.timestamp()  # pylint: disable=no-member
    src = absolute_url(image, request)
    if previous_src is None:
        previous_src = src
    return camel_dict({
        'type': 'image:reload',
        'payload': {
            'src': previous_src,
            'new_src': src,
            'timestamp': timestamp,
        }
    })


#
# Widget refresh event helper
#

def _create_widget(form, field_name, request=None):
    """Widget factory"""
    field = form.fields[field_name]
    factory = field.widget_factory.get(form.mode)
    if request is None:
        request = form.request
    if factory is not None:
        widget = factory(field.field, request)
    else:
        widget = getMultiAdapter((field.field, request), IFieldWidget)
    widget.name = expand_prefix(form.prefix) + expand_prefix(form.widgets.prefix) + field.__name__
    widget.id = widget.name.replace('.', '-')
    widget.form = form
    widget.context = form.get_content()
    widget.mode = form.mode
    widget.ignore_request = True
    widget.ignore_context = False
    alsoProvides(widget, IFormAware)
    alsoProvides(widget, IContextAware)
    widget.update()
    return widget


def get_json_widget_refresh_event(form: IForm, field_name: str, request: IRequest=None):
    """Get widget refresh event (used by MyAMS.js UI)"""
    if request is None:
        request = form.request
    widget = _create_widget(form, field_name, request)
    widget_config = request.registry.queryMultiAdapter((widget.form, request), IUIConfiguration,
                                                       name=widget.field.getName())
    if widget_config is None:
        widget_config = request.registry.queryMultiAdapter((widget, request), IUIConfiguration)
    if widget_config is not None:
        widget_ui_config = widget_config.to_ui_config()
        if widget_ui_config is not None:
            return camel_dict({
                'type': 'field:refresh',
                'payload': {
                    'form_id': get_form_id(form),
                    'field': widget_ui_config
                }
            })


#
# JSON table refresh event helper
#

def get_json_table_refresh_event(context, request, table_factory):
    """Get table refresh event (used by MyAMS.js UI)"""
    table = create_object(table_factory, context=context, request=request)
    table.update()
    table_config = request.registry.queryMultiAdapter((table, request),
                                                      IContentUIConfiguration)
    return camel_dict({
        'type': 'datatable:reload',
        'payload': {
            'table_id': get_table_id(table),
            'data': [
                table_config.render_row(row)
                for row in table.rows
            ]
        }
    })


#
# JSON table row add event helper
#

def get_json_table_row_add_event(context, request, table_factory, item):
    """Get table row add event (used by MyAMS.js UI)"""
    table = create_object(table_factory, context=context, request=request)
    table.update()
    row = table.setup_row(item)
    row_data = get_row_data(table, row)
    return camel_dict({
        'type': 'datatable:row:append',
        'payload': {
            'table_id': table.id,
            'row_id': row_data.get('id'),
            'data': row_data
        }
    })


#
# JSON table row refresh event helper
#

def get_json_table_row_refresh_event(context, request, table_factory, item):
    """Get table row refresh event (used by MyAMS.js UI)"""
    if ITable.providedBy(table_factory):
        table = table_factory
    else:
        table = create_object(table_factory, context=context, request=request)
        table.update()
    row = table.setup_row(item)
    row_data = get_row_data(table, row)
    return camel_dict({
        'type': 'datatable:row:reload',
        'payload': {
            'table_id': table.id,
            'row_id': row_data.get('id'),
            'data': row_data
        }
    })


#
# JSON table row delete event helper
#

def get_json_table_row_delete_event(context, request, table_factory, item):
    """Get table row delete event (used by MyAMS.js UI)"""
    table = create_object(table_factory, context=context, request=request)
    table.update()
    row = table.setup_row(item)
    row_data = get_row_data(table, row)
    return camel_dict({
        'type': 'datatable:row:reload',
        'payload': {
            'table_id': table.id,
            'row_id': row_data.get('id'),
            'data': None,
            'remove': True
        }
    })
