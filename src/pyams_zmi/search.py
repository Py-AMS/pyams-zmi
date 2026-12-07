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

"""PyAMS_zmi.search module

This module provides a little set of base classes which can be used in search forms.
"""

from pyramid.interfaces import IView
from pyramid.view import view_config
from zope.interface import Interface, implementer

from myams_js.interfaces import IContentUIConfiguration, IUIConfiguration
from myams_js.ui import UIComponentConfigurator
from pyams_form.button import Buttons
from pyams_form.field import Fields
from pyams_form.form import get_form_id
from pyams_form.interfaces.form import IFormFields
from pyams_form.subform import InnerAddForm
from pyams_pagelet.pagelet import Pagelet
from pyams_utils.adapter import adapter_config
from pyams_utils.dict import DotDict, camel_dict, merge_dict
from pyams_utils.factory import get_object_factory, is_interface
from pyams_viewlet.viewlet import Viewlet
from pyams_zmi.form import AdminAddForm
from pyams_zmi.interfaces import IAdminLayer, IPageTitle
from pyams_zmi.interfaces.form import ISearchButtons, ISearchInfo, ISearchView, IViewletSearchView
from pyams_zmi.table import TableAdminView
from pyams_zmi.ui.form import AdminEditFormUIConfiguration
from pyams_zmi.view import InnerAdminView

__docformat__ = 'restructuredtext'

from pyams_zmi import _  # pylint: disable=ungrouped-imports


# pylint: disable=abstract-method
class SearchForm(AdminAddForm):
    """Base search form"""

    title = _("Search form")
    legend = _("Search criteria")

    buttons = Buttons(ISearchButtons)

    ajax_form_handler = 'search-results.html/get-results.json'
    ajax_form_target = '#search-results'


@adapter_config(required=(Interface, IAdminLayer, SearchForm),
                provides=IFormFields)
def search_form_fields(context, request, form):
    """Search form fields getter"""
    return Fields(ISearchInfo)


@implementer(ISearchView)
class SearchView(InnerAdminView):
    """Base search view"""

    search_form = SearchForm

    def __init__(self, context, request):
        super().__init__(context, request)
        factory = get_object_factory(self.search_form)
        self.search_form = factory(context, request)

    def update(self):
        """Search view update"""
        super().update()  # pylint: disable=no-member
        self.search_form.update()


@adapter_config(required=(ISearchView, IAdminLayer),
                provides=IUIConfiguration)
class SearchViewUIConfiguration(UIComponentConfigurator):
    """Search view UI configuration"""
    
    def to_ui_config(self, **kwargs):
        request = self.request
        form_config = request.registry.queryMultiAdapter((self.context.search_form, request),
                                                         IUIConfiguration)
        if form_config is not None:
            form_ui_config = form_config.to_ui_config(**kwargs)
            if form_ui_config is not None:
                form_ui_config['content'].append({
                    'component': 'ui.content-container',
                    'props': {
                        'id': self.context.search_form.ajax_form_target[1:]
                    }
                })
                return form_ui_config
        return None


@implementer(IViewletSearchView)
class ViewletSearchView(Viewlet):
    """Inner search view"""

    search_form = SearchForm

    def __init__(self, context, request, view, manager):
        super().__init__(context, request, view, manager)
        factory = get_object_factory(self.search_form) if is_interface(self.search_form) \
            else self.search_form
        self.search_form = factory(context, request, view)

    def update(self):
        """Search view update"""
        super().update()  # pylint: disable=no-member
        self.search_form.update()


@adapter_config(required=(IViewletSearchView, IAdminLayer),
                provides=IUIConfiguration)
class ViewletSearchViewUIConfiguration(AdminEditFormUIConfiguration):
    """Viewlet search view UI configuration"""
    
    def __init__(self, context, request):
        super().__init__(context.search_form, request)

    def to_ui_config(self, **kwargs):
        yield self.get_form_configuration(**kwargs)
        yield {
            'component': 'ui.content-container',
            'props': {
                'id': self.context.ajax_form_target[1:]
            }
        }


@implementer(IView)
class SearchResultsView(TableAdminView, Pagelet):
    """Search results view"""

    title = None
    
    search_form = SearchForm


@view_config(name='get-results.json',
             context=SearchResultsView,
             request_type=IAdminLayer, request_method='POST',
             require_csrf=False,
             renderer='json')
def get_search_view_results(request):
    """Search view JSON results getter"""
    table = request.context.table
    table_config = request.registry.queryMultiAdapter((table, request), IContentUIConfiguration)
    if table_config is not None:
        table.update()
        table_ui_config = table_config.to_ui_config()
        return camel_dict({
            'status': 'success',
            '@myams.events': [
                {
                    'type': 'content:reload',
                    'payload': {
                        'target_id': request.context.search_form.ajax_form_target[1:],
                        'content': [{
                            'component': 'ui.card',
                            'props': {
                                'title': request.localizer.translate(request.context.table_label),
                                'class_name': 'mt-3',
                                'items': [table_ui_config]
                            }
                        }]
                    }
                }
            ]
        })
    return {}


@adapter_config(required=(Interface, IAdminLayer, SearchResultsView),
                provides=IPageTitle)
def search_results_title(context, request, view):  # pylint: disable=unused-argument
    """Search results view title adapter"""
    return ' '
