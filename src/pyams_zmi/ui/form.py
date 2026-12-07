# All Rights Reserved.
#
# This software is subject to the provisions of the Zope Public License,
# Version 2.1 (ZPL).  A copy of the ZPL should accompany this distribution.
# THIS SOFTWARE IS PROVIDED "AS IS" AND ANY AND ALL EXPRESS OR IMPLIED
# WARRANTIES ARE DISCLAIMED, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
# WARRANTIES OF TITLE, MERCHANTABILITY, AGAINST INFRINGEMENT, AND FITNESS
# FOR A PARTICULAR PURPOSE.
#

from inspect import isgenerator

from pyramid.interfaces import IRequest
from zope.interface import Interface

from myams_js.interfaces import IContentUIConfiguration, IModalUIConfiguration, IUIConfiguration, IUIData
from myams_js.ui import UIComponentConfigurator, get_content_provider_ui_configuration
from pyams_form.ajax import AJAXErrorRenderer
from pyams_form.form import get_form_id
from pyams_form.interfaces import HIDDEN_MODE
from pyams_form.interfaces.error import IAJAXErrorsRenderer
from pyams_form.interfaces.form import IForm, IGroup, ISubForm
from pyams_skin.interfaces.view import IModalPage
from pyams_utils.adapter import ContextRequestAdapter, adapter_config, query_adapter
from pyams_utils.dict import DotDict, merge_dict
from pyams_utils.interfaces import ICacheKeyValue, MISSING_INFO
from pyams_zmi.form import AdminAddForm, AdminDisplayForm, AdminEditForm
from pyams_zmi.interfaces import IAdminLayer
from pyams_zmi.interfaces.form import IFormGroupChecker, IFormGroupSwitcher
from pyams_zmi.interfaces.table import ITableGroupSwitcher

__docformat__ = 'restructuredtext'

from pyams_zmi import _


MYAMS_IGNORE_FRAME_KEY = 'myams:ignore_frame'
MYAMS_IGNORE_LEGEND_KEY = 'myams:ignore_legend'


@adapter_config(required=(IForm, IAdminLayer),
                provides=IUIConfiguration)
class FormUIConfiguration(UIComponentConfigurator):
    """Form UI configuration"""

    create_widgets_fieldset = True

    def get_form_content(self):
        """Get form content"""
        return self.context.form_content

    def get_widgets(self):
        """Get form widgets"""
        yield from self.context.widgets.values()

    def get_widget_config(self, widget, **kwargs):
        """Get widget configuration"""
        form = self.context
        request = self.request
        widget_config = request.registry.queryMultiAdapter((widget.context, request, widget.form), IUIConfiguration,
                                                           name=f'{widget.field.getName()}::{widget.mode}')
        if widget_config is None:
            widget_config = request.registry.queryMultiAdapter((widget.context, request, widget.form), IUIConfiguration,
                                                               name=widget.field.getName())
        if widget_config is None:
            widget_config = request.registry.queryMultiAdapter((widget.form, request), IUIConfiguration,
                                                               name=widget.field.getName())
        if widget_config is None:
            widget_config = request.registry.queryMultiAdapter((widget, request),
                                                               IUIConfiguration,
                                                               name=widget.mode)
        if widget_config is None:
            widget_config = request.registry.queryMultiAdapter((widget, request),
                                                               IUIConfiguration)
        if widget_config is not None:
            configuration = widget_config.to_ui_config(**kwargs)
            ui_data = query_adapter(IUIData, request, widget, form)
            if ui_data is not None:
                merge_dict(ui_data.ui_data, configuration)
            return configuration
        return None

    def get_base_widgets_config(self, **kwargs):
        """Get base form widgets configuration"""
        result = []
        bare = True
        for widget in self.get_widgets():
            if bare and (widget.mode != HIDDEN_MODE):
                bare = False
            configuration = self.get_widget_config(widget, **kwargs)
            if configuration is not None:
                result.append(configuration)
            else:
                result.append({
                    'type': f'ui.widget::{widget.__class__.__name__}',
                    'name': widget.name,
                })
        return result, bare

    def get_widgets_config(self, result, **kwargs):
        """Get form widgets configuration"""
        form = self.context
        request = self.request
        widgets_config, bare = self.get_base_widgets_config(**kwargs)
        if widgets_config:
            if self.create_widgets_fieldset:
                # widgets frame configuration
                ignore_frame = kwargs.pop(MYAMS_IGNORE_FRAME_KEY, False)
                if ignore_frame:
                    result.extend(widgets_config)
                else:
                    translate = request.localizer.translate
                    ignore_legend = kwargs.pop(MYAMS_IGNORE_LEGEND_KEY, False) or ignore_frame
                    result.append({
                        'sub_form_type': 'fieldset',
                        'fieldset': {
                            'legend': translate(form.legend) if form.legend and not (bare or ignore_legend) else None,
                            'collapsible': False,
                            'label_cols': getattr(form, 'label_css_class', None),
                            'field_cols': getattr(form, 'input_css_class', None),
                            'content': widgets_config
                        }
                    })
            else:
                result.extend(widgets_config)

    def get_inner_form_config(self, result: list, inner_form: IForm, request: IRequest, **kwargs):
        """Get inner form configuration"""
        base_config = kwargs.pop('base_config', {})
        inner_config = request.registry.queryMultiAdapter((inner_form, request),
                                                          IUIConfiguration)
        if inner_config is not None:
            append = result.append
            ui_configuration = inner_config.to_ui_config(**kwargs)
            if isgenerator(ui_configuration):
                for config in ui_configuration:
                    merge_dict(base_config, config)
                    append(config)
            else:
                merge_dict(base_config, ui_configuration)
                append(ui_configuration)
    
    def get_groups(self):
        """Get form groups"""
        yield from getattr(self.context, 'groups', ())

    def get_groups_config(self, result, **kwargs):
        """Get form groups configuration"""
        request = self.request
        for group in self.get_groups():
            self.get_inner_form_config(result, group, request, **kwargs)

    def get_subforms(self):
        """Get form sub-forms"""
        yield from getattr(self.context, 'subforms', ())

    def get_subforms_config(self, result, **kwargs):
        """Get form sub-forms configuration"""
        request = self.request
        for sub_form in self.get_subforms():
            self.get_inner_form_config(result, sub_form, request, **kwargs)
            
    def get_tabforms(self):
        """Get form tab-forms"""
        yield from getattr(self.context, 'tabforms', ())

    def get_tabforms_config(self, result, **kwargs):
        """Get form tab-forms configuration"""
        request = self.request
        translate = request.localizer.translate
        tabs = []
        for index, tab_form in enumerate(self.get_tabforms()):
            tab_config = []
            base_config = {
                'id': f'tab{index}_{ICacheKeyValue(tab_form)}'
            }
            kwargs[MYAMS_IGNORE_LEGEND_KEY] = True
            self.get_inner_form_config(tab_config, tab_form, request,
                                       base_config=base_config, **kwargs)
            bare = not any(filter(lambda x: x.mode != HIDDEN_MODE, tab_form.widgets.values()))
            if len(tab_config) == 1:
                tabs.append(merge_dict({
                    'fieldset': {
                        'legend': translate(tab_form.title) if tab_form.title and not bare else None,
                    }
                }, tab_config[0]))
            elif tab_config:
                tabs.append(merge_dict(base_config, {
                    'sub_form_type': 'fieldset',
                    'fieldset': {
                        'id': f'tab{index}_{ICacheKeyValue(tab_form)}',
                        'legend': translate(tab_form.title) if tab_form.title and not bare else None,
                        'label_cols': getattr(tab_form, 'label_css_class', None),
                        'field_cols': getattr(tab_form, 'input_css_class', None),
                        'content': tab_config
                    }
                }))
        if tabs:
            result.append({
                'sub_form_type': 'tabs',
                'tabs': {
                    'default_tab': tabs[0].get('id'),
                    'items': tabs
                }
            })

    def to_ui_config(self, **kwargs):
        form = self.context
        request = self.request
        result = []
        append = result.append
        # form header
        # if not IModalPage.providedBy(form):
        header_config = get_content_provider_ui_configuration('pyams.form_header', form, request,
                                                              context=self.get_form_content())
        if header_config is not None:
            append(header_config)
        # form help configuration
        help_config = get_content_provider_ui_configuration('pyams.help', form, request,
                                                              context=self.get_form_content())
        if help_config is not None:
            append(help_config)
        # form prefix configuration
        prefix_config = get_content_provider_ui_configuration('pyams.prefix', form, request,
                                                              context=self.get_form_content())
        if prefix_config is not None:
            append(prefix_config)
        # widgets configuration
        self.get_widgets_config(result, **kwargs)
        # form suffix configuration
        suffix_config = get_content_provider_ui_configuration('pyams.suffix', form, request,
                                                              context=self.get_form_content())
        if suffix_config is not None:
            append(suffix_config)
        # groups configuration
        self.get_groups_config(result, **kwargs)
        # inner sub-forms configuration
        self.get_subforms_config(result, **kwargs)
        # inner tab-forms configuration
        self.get_tabforms_config(result, **kwargs)
        # form footer
        # if not IModalPage.providedBy(form):
        footer_config = get_content_provider_ui_configuration('pyams.form_footer', form, request,
                                                              context=self.get_form_content())
        if footer_config is not None:
            append(footer_config)
        return result


class SubFormUIConfiguration(FormUIConfiguration):
    """Subform UI configuration adapter"""

    def to_ui_config(self, **kwargs):
        yield from super().to_ui_config(**kwargs)

    
@adapter_config(required=(IGroup, IAdminLayer),
                provides=IUIConfiguration)
class FormGroupUIConfiguration(FormUIConfiguration):
    """Form group UI configuration adapter"""
    
    def to_ui_config(self, **kwargs):
        group = self.context
        request = self.request
        translate = request.localizer.translate
        kwargs[MYAMS_IGNORE_FRAME_KEY] = True
        bare = not any(filter(lambda x: x.mode != HIDDEN_MODE, group.widgets.values()))
        result = {
            'sub_form_type': 'fieldset',
            'fieldset': {
                'legend': translate(group.legend) if group.legend and not bare else None,
                'mode': group.mode,
                'collapsible': False,
                'label_cols': getattr(group, 'label_css_class', None),
                'field_cols': getattr(group, 'input_css_class', None),
                'content': super().to_ui_config(**kwargs)
            }
        }
        form_id = f"{group.prefix.strip('.').replace('.', '-')}_{ICacheKeyValue(group.get_content())}"
        if form_id != get_form_id(group.parent_form):
            result['id'] = form_id
        return result


@adapter_config(required=(IFormGroupSwitcher, IAdminLayer),
                provides=IUIConfiguration)
class FormGroupSwitcherUIConfiguration(FormUIConfiguration):
    """Form group switcher UI configuration"""

    def to_ui_config(self, **kwargs):
        switcher = self.context
        request = self.request
        translate = request.localizer.translate
        kwargs[MYAMS_IGNORE_FRAME_KEY] = True
        result = {
            'sub_form_type': 'fieldset',
            'fieldset': {
                'legend': translate(switcher.legend) if switcher.legend else None,
                'mode': switcher.mode,
                'collapsible': True,
                'collapsed': switcher.state == 'closed',
                'label_cols': getattr(switcher, 'label_css_class', None),
                'field_cols': getattr(switcher, 'input_css_class', None),
                'content': super().to_ui_config(**kwargs)
            }
        }
        form_id = f"{switcher.prefix.strip('.').replace('.', '-')}_{ICacheKeyValue(switcher.get_content())}"
        if form_id != get_form_id(switcher.parent_form):
            result['id'] = form_id
        return result


@adapter_config(required=(ISubForm, IAdminLayer),
                provides=IUIConfiguration)
def subform_ui_configuration(form, request):
    """Subform UI configuration adapter"""
    if IFormGroupSwitcher.providedBy(form):
        return FormGroupSwitcherUIConfiguration(form, request)
    return SubFormUIConfiguration(form, request)


@adapter_config(required=(ITableGroupSwitcher, IAdminLayer),
                provides=IUIConfiguration)
class TableGroupSwitcherUIConfiguration(FormUIConfiguration):
    """Table group switcher UI configuration"""

    def to_ui_config(self, **kwargs):
        switcher = self.context
        request = self.request
        translate = request.localizer.translate
        table_config = request.registry.queryMultiAdapter((switcher.table, request), IContentUIConfiguration)
        if table_config is not None:
            content = []
            toolbar_config = get_content_provider_ui_configuration('pyams.toolbar', switcher.table, request)
            if toolbar_config is not None:
                merge_dict({
                    'props': {
                        'class_name': 'myams-toolbar d-flex flex-row justify-content-end align-items-center',
                        'bare': False
                    }
                }, toolbar_config)
                content.append(toolbar_config)
            help_config = get_content_provider_ui_configuration('pyams.help', switcher.table, request)
            if help_config is not None:
                content.append(help_config)
            prefix_config = get_content_provider_ui_configuration('pyams.prefix', switcher.table, request)
            if prefix_config is not None:
                content.append(prefix_config)
            content.append(table_config.to_ui_config(**kwargs))
            suffix_config = get_content_provider_ui_configuration('pyams.suffix', switcher.table, request)
            if suffix_config is not None:
                content.append(suffix_config)
            return {
                'sub_form_type': 'fieldset',
                'fieldset': {
                    'legend': translate(switcher.legend) if switcher.legend else None,
                    'mode': switcher.switcher_mode,
                    'collapsible': True,
                    'collapsed': switcher.state == 'closed',
                    'class_name': 'p-2',
                    'label_cols': getattr(switcher, 'label_css_class', None),
                    'field_cols': getattr(switcher, 'input_css_class', None),
                    'content': content
                }
            }
        return {}


@adapter_config(required=(IFormGroupChecker, IAdminLayer),
                provides=IUIConfiguration)
class FormGroupCheckerUIConfiguration(FormUIConfiguration):
    """Form group checker UI configuration"""

    def get_widgets(self):
        """Get form widgets"""
        yield from filter(lambda x: x is not self.context.checker_widget,
                          self.context.widgets.values())

    def to_ui_config(self, **kwargs):
        checker = self.context
        request = self.request
        translate = request.localizer.translate
        kwargs[MYAMS_IGNORE_FRAME_KEY] = True
        result = {
            'sub_form_type': 'fieldset',
            'fieldset': {
                'legend': translate(checker.legend) if checker.legend else None,
                'mode': checker.mode,
                'collapsible': checker.checker_mode == 'hide',
                'switch_field_name': checker.checker_widget.name,
                'switch_value': checker.checker_widget.items[0]['value'],
                'switch_empty_marker': True,
                'switch_checked': checker.checker_state == 'on',
                'label_cols': getattr(checker, 'label_css_class', None),
                'field_cols': getattr(checker, 'input_css_class', None),
                'content': super().to_ui_config(**kwargs)
            }
        }
        form_id = f"{checker.prefix.strip('.').replace('.', '-')}_{ICacheKeyValue(checker.context)}"
        if form_id != get_form_id(checker.parent_form):
            result['id'] = form_id
        return result


@adapter_config(required=(AdminAddForm, IAdminLayer),
                provides=IUIConfiguration)
@adapter_config(required=(AdminEditForm, IAdminLayer),
                provides=IUIConfiguration)
class AdminEditFormUIConfiguration(FormUIConfiguration):
    """Admin edit form UI configuration adapter"""

    def get_form_configuration(self, **kwargs):
        """Get form configuration"""
        form = self.context
        return DotDict({
            'component': 'form.dynamic',
            'props': {
                'config': {
                    'id': get_form_id(form),
                    'mode': form.mode,
                    'action': form.get_ajax_handler(),
                    'method': form.method,
                    'content': super().to_ui_config(**kwargs),
                    'buttons': self.get_buttons_configuration(**kwargs)
                }
            }
        })

    def get_buttons_configuration(self, **kwargs):
        """Get form buttons configuration"""
        form = self.context
        request = self.request
        actions_config = []
        for action_name, action in form.actions.items():
            button = form.buttons[action_name]
            button_config = request.registry.queryMultiAdapter((form.context, request, form),
                                                               IUIConfiguration,
                                                               name=action_name)
            if button_config is None:
                button_config = request.registry.queryMultiAdapter((action, button, request),
                                                                   IUIConfiguration)
            if button_config is not None:
                configuration = button_config.to_ui_config()
                ui_data = query_adapter(IUIData, request, button, form)
                if ui_data is not None:
                    merge_dict(ui_data.ui_data, configuration)
                actions_config.append(configuration)
        return actions_config

    def to_ui_config(self, **kwargs):
        """UI configuration getter"""
        form = self.context
        request = self.request
        translate = request.localizer.translate
        content = []
        # breadcrumbs
        breads_config = get_content_provider_ui_configuration('pyams.breadcrumbs', form, request)
        if breads_config is not None:
            content.append(breads_config)
        # form header
        if not IModalPage.providedBy(form):
            header_config = get_content_provider_ui_configuration('pyams.header', form, request,
                                                                  rendered=True)
            if header_config is not None:
                content.append(header_config)
        # main card
        card = DotDict({
            'component': 'ui.card',
            'props': {
                'title': translate(form.title)
            }
        })
        if hasattr(form, 'back_url'):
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
                            'target': getattr(form, 'back_url') or '/admin'
                        }
                    }
                }
            ]
        # form toolbar configuration
        toolbar_config = get_content_provider_ui_configuration('pyams.toolbar', form, request)
        if toolbar_config is not None:
            card['props']['toolbar'] = [toolbar_config]
        children = []
        # main form configuration
        form_config = self.get_form_configuration(**kwargs)
        children.append(form_config)
        # form footer
        if not IModalPage.providedBy(form):
            footer_config = get_content_provider_ui_configuration('pyams.footer', form, request)
            if footer_config is not None:
                children.append(footer_config)
        # final card
        if IModalPage.providedBy(form):
            content.extend(children)
        else:
            card.children = children
            content.append(card)
        result = {
            'content': content
        }
        # check modal configuration
        modal_config = request.registry.queryMultiAdapter((form, request), IModalUIConfiguration)
        if modal_config is not None:
            result = merge_dict(modal_config.to_ui_config(**kwargs), result)
        return result


@adapter_config(required=(AdminDisplayForm, IAdminLayer),
                provides=IUIConfiguration)
class AdminDisplayFormUIConfiguration(AdminEditFormUIConfiguration):
    """Admin display form UI configuration adapter"""
    
    def get_form_configuration(self, **kwargs):
        """Get form configuration"""
        form = self.context
        return DotDict({
            'component': 'form.dynamic',
            'props': {
                'config': {
                    'id': get_form_id(form),
                    'mode': form.mode,
                    'content': super(AdminEditFormUIConfiguration, self).to_ui_config(**kwargs)
                }
            }
        })

    def get_buttons_configuration(self, **kwargs):
        """Get form buttons configuration"""
        return []


@adapter_config(required=(IModalPage, IAdminLayer),
                provides=IModalUIConfiguration)
class ModalPageUIConfiguration(ContextRequestAdapter):
    """Modal page UI configuration"""
    
    def to_ui_config(self, **kwargs):
        """UI configuration getter"""
        view = self.context
        translate = self.request.localizer.translate
        return {
            'title': translate(view.title) if IForm.providedBy(view) else MISSING_INFO,
            'title_format': 'html',
            'size': view.modal_class.split('-')[-1]
        }


#
# Form errors UI renderer
#

@adapter_config(required=(Interface, IAdminLayer, IForm),
                provides=IAJAXErrorsRenderer)
class AJAXFormErrorsUIRenderer(AJAXErrorRenderer):
    """AJAX form errors UI renderer"""
    
    @classmethod
    def get_widget_error(cls, error, status, translate):
        message = translate(error.message)
        if hasattr(error, 'widget'):
            widget = error.widget
            if widget is not None:
                status.setdefault('@myams.errors', []).append({
                    'field': widget.name,
                    'message': message
                })
            else:
                error_message = {'message': message}
                if error_message not in status.get('@myams.errors', ()):
                    status.setdefault('@myams.errors', []).append(error_message)
        else:
            if message not in status.get('@myams.errors', ()):
                status.setdefault('@myams.errors', []).append(message)
