# All Rights Reserved.
#
# This software is subject to the provisions of the Zope Public License,
# Version 2.1 (ZPL).  A copy of the ZPL should accompany this distribution.
# THIS SOFTWARE IS PROVIDED "AS IS" AND ANY AND ALL EXPRESS OR IMPLIED
# WARRANTIES ARE DISCLAIMED, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
# WARRANTIES OF TITLE, MERCHANTABILITY, AGAINST INFRINGEMENT, AND FITNESS
# FOR A PARTICULAR PURPOSE.
#

from pyramid.httpexceptions import HTTPForbidden
from pyramid.interfaces import IRequest

from myams_js.interfaces import IContentUIConfiguration, IUIConfiguration
from myams_js.ui import UIComponentConfigurator, get_content_provider_ui_configuration
from pyams_form.interfaces.form import IForm
from pyams_layer.interfaces import IPyAMSLayer
from pyams_layer.skin import apply_skin
from pyams_security.interfaces.base import VIEW_SYSTEM_PERMISSION
from pyams_skin.interfaces.view import IInnerPage
from pyams_utils.adapter import adapter_config
from pyams_utils.dict import DotDict
from pyams_utils.interfaces import MISSING_INFO
from pyams_zmi.interfaces import IAdminView, IPageTitle, PYAMS_ADMIN_SKIN_NAME

__docformat__ = 'restructuredtext'

from pyams_zmi import _


@adapter_config(required=(IAdminView, IPyAMSLayer),
                provides=IUIConfiguration)
class AdminViewUIConfiguration(UIComponentConfigurator):
    """Admin view UI configuration"""
    
    def to_ui_config(self, **kwargs):
        """UI configuration getter"""
        view = self.context
        request = self.request
        if not request.has_permission(VIEW_SYSTEM_PERMISSION, context=view.context):
            raise HTTPForbidden
        apply_skin(request, PYAMS_ADMIN_SKIN_NAME)
        registry = request.registry
        title = registry.queryMultiAdapter((view.context, request, view), IPageTitle)
        result = {
            'id': request.view_name,
            'title': title or MISSING_INFO,
            'layout': {
                'type': 'sidebar',
                'content_container_id': 'main-content'
            }
        }
        header_config = get_content_provider_ui_configuration('pyams.page_header', view, request)
        if header_config is not None:
            result['layout'].setdefault('header', []).append(header_config)
        sidebar_config = get_content_provider_ui_configuration('pyams.page_aside', view, request)
        if sidebar_config is not None:
            result['layout'].setdefault('sidebar', []).append(sidebar_config)
        return result


@adapter_config(required=(IInnerPage, IPyAMSLayer),
                provides=IUIConfiguration)
class InnerPageUIConfiguration(UIComponentConfigurator):
    """Inner page UI configuration"""

    content_header_providers = {
        'pyams.breadcrumbs': {},
        'pyams.header': {
            'rendered': True
        }
    }
    content_footer_providers = {
        'pyams.footer': {}
    }
    card_header_providers = {
        'pyams.prefix': {
            'context': lambda form: form.get_content() if IForm.providedBy(form) else form
        },
        'pyams.help': {}
    }
    card_footer_providers = {
        'pyams.suffix': {
            'context': lambda form: form.get_content() if IForm.providedBy(form) else form
        }
    }

    def get_content_provider_config(self, result: list, name: str, view: IInnerPage, request: IRequest, **kwargs) -> list:
        """Get content provider configuration"""
        provider_config = get_content_provider_ui_configuration(name, view, request, **kwargs)
        if provider_config is not None:
            result.append(provider_config)
        return result

    def get_content_providers(self, result: list, providers: dict, view: IInnerPage, request: IRequest) -> list:
        """Get content providers configuration"""
        for provider_name, kwargs in providers.items():
            new_args = {}
            for key, value in kwargs.items():
                new_args[key] = value(view) if callable(value) else value
            self.get_content_provider_config(result, provider_name, view, request, **new_args)
        return result

    def get_card_config(self, result: list, view: IInnerPage, request: IRequest, **kwargs) -> dict:
        """Main view card getter"""
        translate = request.localizer.translate
        card = DotDict({
            'component': 'ui.card',
            'props': {
                'title': translate(view.title) if view.title else MISSING_INFO,
            }
        })
        # card title back URL
        if hasattr(view, 'back_url'):
            card.props.prefix = [
                {
                    'component': 'ui.icon',
                    'props': {
                        'title': translate(_("Back to parent page")),
                        'name': 'fa6/FaBackward',
                        'size': '1.5em',
                        'className': 'text-primary',
                        'action': {
                            'type': 'redirect',
                            'target': getattr(view, 'back_url') or '/admin'
                        }
                    }
                }
            ]
        # card toolbar configuration
        toolbar_config = get_content_provider_ui_configuration('pyams.toolbar', view, request)
        if toolbar_config is not None:
            card['props']['toolbar'] = [toolbar_config]
        children = []
        # card header
        self.get_content_providers(children, self.card_header_providers, view, request)
        # card content
        self.get_content_config(children, view, request, **kwargs)
        # card footer
        self.get_content_providers(children, self.card_footer_providers, view, request)
        # card finalization
        card.children = children
        return card

    def get_content_config(self, result: list, view: IInnerPage, request: IRequest, **kwargs) -> list:
        """Main view content getter"""
        content_config = request.registry.queryMultiAdapter((view, request),
                                                            IContentUIConfiguration)
        if content_config is not None:
            result.append(content_config.to_ui_config(**kwargs))
        return result

    def to_ui_config(self, **kwargs):
        """UI configuration getter"""
        view = self.context
        request = self.request
        content = []
        self.get_content_providers(content, self.content_header_providers, view, request)
        # main card
        content.append(self.get_card_config(content, view, request, **kwargs))
        # content footer
        self.get_content_providers(content, self.content_footer_providers, view, request)
        return {
            'content': content
        }
