# All Rights Reserved.
#
# This software is subject to the provisions of the Zope Public License,
# Version 2.1 (ZPL).  A copy of the ZPL should accompany this distribution.
# THIS SOFTWARE IS PROVIDED "AS IS" AND ANY AND ALL EXPRESS OR IMPLIED
# WARRANTIES ARE DISCLAIMED, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
# WARRANTIES OF TITLE, MERCHANTABILITY, AGAINST INFRINGEMENT, AND FITNESS
# FOR A PARTICULAR PURPOSE.
#

from zope.contentprovider.interfaces import IContentProvider

from myams_js.interfaces import IUIConfiguration
from myams_js.ui import UIComponentConfigurator
from pyams_file.interfaces import IFile, IImageFile
from pyams_form.interfaces import HIDDEN_MODE, INPUT_MODE
from pyams_form.interfaces.widget import ICheckBoxWidget, IFileWidget, IObjectWidget, IOrderedSelectWidget, \
    IPasswordWidget, ISelectWidget, ITextAreaWidget, ITextLinesWidget, ITextWidget
from pyams_skin.interfaces import BOOTSTRAP_SIZES
from pyams_skin.interfaces.schema import IBootstrapThumbnailSelection
from pyams_skin.interfaces.widget import IBootstrapDevicesBooleanWidget, IBootstrapThumbnailsSelectionWidget, \
    IColorWidget, IDateWidget, IDatesRangeWidget, IDatetimeWidget, IDatetimesRangeWidget, \
    IHTMLWidget, IHTTPMethodWidget, IOrderedListWidget, ITextCopyWidget, ITimeWidget
from pyams_utils.adapter import adapter_config
from pyams_utils.date import get_timestamp
from pyams_utils.dict import merge_dict
from pyams_utils.interfaces.data import IObjectData
from pyams_utils.interfaces.form import NO_VALUE_STRING
from pyams_utils.url import absolute_url
from pyams_zmi.interfaces import IAdminLayer
from pyams_zmi.ui.form import FormUIConfiguration, MYAMS_IGNORE_FRAME_KEY

__docformat__ = 'restructuredtext'

from pyams_zmi import _


def get_widget_configuration(form, widget_name, source=None):
    """Get widget configuration"""
    widget = form.widgets.get(widget_name)
    if widget is not None:
        request = form.request
        registry = request.registry
        configuration = registry.queryMultiAdapter((widget, request), IUIConfiguration)
        if configuration is not None:
            return merge_dict(source or {},
                              configuration.to_ui_config())
    return None

    
class BaseWidgetUIConfiguration(UIComponentConfigurator):
    """Base widget UI configuration adapter"""

    widget_type = None

    def to_ui_config(self, **kwargs):
        widget = self.context
        request = self.request
        translate = request.localizer.translate
        result = {
            'type': self.widget_type,
            'name': widget.name,
            'label': translate(widget.label),
            'mode': widget.mode,
            'required': widget.required,
            'disabled': widget.disabled,
            'read_only': getattr(widget, 'readonly', None) == 'readonly',
            'default_value': widget.value,
            'label_cols': getattr(widget, 'label_css_class', None),
            'field_cols': getattr(widget, 'input_css_class', None),
            'props': {
                'input_class_name': widget.klass,
                'description': translate(widget.title) if widget.title
                        else translate(widget.field.description) if widget.field.description
                        else None,
            }
        }
        prefix = getattr(widget, 'prefix', None)
        if prefix is not None:
            prefix_config = request.registry.queryMultiAdapter((prefix, request), IUIConfiguration)
            if prefix_config is not None:
                prefix_ui_config = prefix_config.to_ui_config(**kwargs)
                if not isinstance(prefix_ui_config, list):
                    prefix_ui_config = [prefix_ui_config]
                result['prefix'] = prefix_ui_config
        suffix = getattr(widget, 'suffix', None)
        if suffix is not None:
            suffix_config = request.registry.queryMultiAdapter((suffix, request), IUIConfiguration)
            if suffix_config is not None:
                suffix_ui_config = suffix_config.to_ui_config(**kwargs)
                if not isinstance(suffix_ui_config, list):
                    suffix_ui_config = [suffix_ui_config]
                result['suffix'] = suffix_ui_config
        return result


@adapter_config(required=(IObjectWidget, IAdminLayer),
                provides=IUIConfiguration)
class ObjectWidgetUIConfiguration(FormUIConfiguration):
    """Object widget UI configuration"""

    widget_type = 'fieldset'
    create_widgets_fieldset = False

    def get_form_content(self):
        return self.context.__parent__.form.form_content  # ObjectWidget is parented to FieldWidgets!

    def to_ui_config(self, **kwargs):
        widget = self.context
        kwargs[MYAMS_IGNORE_FRAME_KEY] = True
        content = super().to_ui_config(**kwargs)
        if content:
            content.append({
                'type': 'text',
                'mode': HIDDEN_MODE,
                'name': f'{widget.name}-empty-marker',
                'default_value': 1,
            })
        return {
            'sub_form_type': self.widget_type,
            'fieldset': {
                'legend': self.request.localizer.translate(widget.label),
                'mode': widget.__parent__.mode,
                'collapsible': False,
                'content': content
            }
        }


@adapter_config(required=(ITextWidget, IAdminLayer),
                provides=IUIConfiguration)
class TextWidgetUIConfiguration(BaseWidgetUIConfiguration):
    """Text widget UI configuration"""

    widget_type = 'form.text'


@adapter_config(required=(ITextCopyWidget, IAdminLayer),
                provides=IUIConfiguration)
class TextCopyWidgetUIConfiguration(TextWidgetUIConfiguration):
    """Text copy widget UI configuration"""

    def to_ui_config(self, **kwargs):
        widget = self.context
        inner_config = super().to_ui_config(**kwargs)
        translate = self.request.localizer.translate
        return {
            'type': 'form.input-group',
            'name': inner_config.get('name'),
            'label': inner_config.get('label'),
            'default_value': widget.value,
            'read_only': inner_config.pop('read_only', None),
            'props': {
                'inner_field': inner_config,
                'description': inner_config.get('props', {}).pop('description', None),
                'buttons': [{
                    'type': 'button',
                    'icon': 'fa6/FaRegClipboard',
                    'title': translate(_("Copy to clipboard")),
                    'variant': 'secondary',
                    'action': {
                        'type': 'custom',
                        'custom_type': 'clipboard.copy'
                    }
                }]
            }
        }

@adapter_config(required=(IPasswordWidget, IAdminLayer),
                provides=IUIConfiguration)
class PasswordWidgetUIConfiguration(BaseWidgetUIConfiguration):
    """Password widget UI configuration"""

    widget_type = 'form.password'


@adapter_config(required=(ITextAreaWidget, IAdminLayer),
                provides=IUIConfiguration)
@adapter_config(required=(ITextLinesWidget, IAdminLayer),
                provides=IUIConfiguration)
class TextAreaWidgetUIConfiguration(BaseWidgetUIConfiguration):
    """Text area widget UI configuration"""

    @property
    def widget_type(self):
        if 'editor' in getattr(self.context, 'widget_css_class', ''):
            return 'form.ace-editor'
        return 'form.textarea'

    def to_ui_config(self, **kwargs):
        widget = self.context
        result = merge_dict({
            'props': {
                'rows': widget.rows
            }
        }, super().to_ui_config(**kwargs))
        if 'editor' in getattr(widget, 'widget_css_class', ''):
            filename = getattr(widget, 'object_data', {}).get('ams-filename', None)
            if filename:
                result['props']['filename'] = filename
        return result


@adapter_config(required=(IDateWidget, IAdminLayer),
                provides=IUIConfiguration)
class DateWidgetUIConfiguration(BaseWidgetUIConfiguration):
    """Date widget UI configuration"""

    widget_type = 'form.date'


@adapter_config(required=(ITimeWidget, IAdminLayer),
                provides=IUIConfiguration)
class TimeWidgetUIConfiguration(BaseWidgetUIConfiguration):
    """Time widget UI configuration"""

    widget_type = 'form.time'


@adapter_config(required=(IDatetimeWidget, IAdminLayer),
                provides=IUIConfiguration)
class DatetimeWidgetUIConfiguration(BaseWidgetUIConfiguration):
    """Datetime widget UI configuration"""

    widget_type = 'form.datetime'


@adapter_config(required=(IDatesRangeWidget, IAdminLayer),
                provides=IUIConfiguration)
class DatesRangeWidgetUIConfiguration(BaseWidgetUIConfiguration):
    """Dates range widget UI configuration"""

    widget_type = 'form.datetime-range'


@adapter_config(required=(IDatetimesRangeWidget, IAdminLayer),
                provides=IUIConfiguration)
class DatetimesRangeWidgetUIConfiguration(BaseWidgetUIConfiguration):
    """Datetime range widget UI configuration"""

    widget_type = 'form.datetime-range'

    def to_ui_config(self, **kwargs):
        return merge_dict({
            'props': {
                'with_time': True
            }
        }, super().to_ui_config(**kwargs))


@adapter_config(required=(ICheckBoxWidget, IAdminLayer),
                provides=IUIConfiguration)
class CheckBoxWidgetUIConfiguration(BaseWidgetUIConfiguration):
    """Check box widget UI configuration"""

    widget_type = 'form.checkbox'

    def to_ui_config(self, **kwargs):
        widget = self.context
        item = widget.items[0]
        translate = self.request.localizer.translate
        return {
            'type': self.widget_type,
            'name': widget.name,
            'mode': widget.mode,
            'label': ' ',
            'required': widget.required,
            'disabled': widget.disabled,
            'readonly': getattr(widget, 'readonly', None),
            'default_value': item['checked'],
            'props': {
                'value': item['value'],
                'empty_marker': True,
                'switch_label': translate(item['label']),
                'description': translate(widget.title) if widget.title else None,
            }
        }


@adapter_config(required=(ISelectWidget, IAdminLayer),
                provides=IUIConfiguration)
class SelectWidgetUIConfiguration(BaseWidgetUIConfiguration):
    """Select widget UI configuration"""

    widget_type  = 'form.react-select'

    def to_ui_config(self, **kwargs):
        widget = self.context
        value = widget.value
        translate = self.request.localizer.translate
        message = getattr(widget, 'prompt_message', '') if widget.mode == INPUT_MODE \
            else getattr(widget, 'no_value_message', '')
        result = merge_dict({
            'options': [
                {
                    'value': item['value'],
                    'label': translate(item['content'])
                }
                for item in widget.items
            ],
            'placeholder': translate(message) if message else None,
            'props': {
                'is_multi': bool(widget.multiple),
                'empty_marker': True,
                'empty_value': NO_VALUE_STRING,
                'is_searchable': True,
                'load_options_url': getattr(widget, 'ajax_url', None)
            }
        }, super().to_ui_config(**kwargs))
        data = IObjectData(widget, None)
        if data is not None:
            if data.object_data.get('ams-select2-options', {}).get('tags', False):
                result['props']['is_creatable'] = True
        if value and (not widget.multiple) and isinstance(value, (list, tuple, set)):
            result['default_value'] = next(iter(value))
        return result


@adapter_config(required=(IOrderedSelectWidget, IAdminLayer),
                provides=IUIConfiguration)
class OrderedSelectWidgetUIConfiguration(SelectWidgetUIConfiguration):
    """Ordered select widget UI configuration"""

    def to_ui_config(self, **kwargs):
        return merge_dict({
            'props': {
                'is_sortable': True
            }
        }, super().to_ui_config(**kwargs))


@adapter_config(required=(IOrderedListWidget, IAdminLayer),
                provides=IUIConfiguration)
class OrderedListWidgetUIConfiguration(BaseWidgetUIConfiguration):
    """Ordered list widget UI configuration"""

    widget_type = 'form.sortable-list'

    def to_ui_config(self, **kwargs):
        widget = self.context
        terms = widget.terms
        return merge_dict({
            'props': {
                'separator': widget.separator
            },
            'options': [
                {
                    'value': term,
                    'label': terms.getTerm(term).title
                }
                for term in widget.value
            ]
        }, super().to_ui_config(**kwargs))


@adapter_config(required=(IFile, IAdminLayer),
                provides=IUIConfiguration)
class FileUIConfiguration(UIComponentConfigurator):
    """File UI configuration"""

    def to_ui_config(self, **kwargs):
        file = self.context
        request = self.request
        widget = kwargs.get('widget')
        timestamp = get_timestamp(file)
        result = {
            'file_name': file.filename,
            'mime_type': file.content_type,
            'size': file.get_size(),
            'download_url': f'{absolute_url(file, request)}?dl=1&_={timestamp}',
            'thumbnail_url': widget.get_thumbnail() if widget is not None else None,
            'show_input': (widget.mode == INPUT_MODE) if widget is not None else False,
            'delete_field_name': f'{widget.name if widget is not None else file.__name__}__deleted',
            'delete_value': True,
        }
        actions_provider = request.registry.queryMultiAdapter((file, request, widget), IContentProvider,
                                                              name='pyams.context_actions')
        if actions_provider is not None:
            actions = []
            actions_provider.update()
            for action in actions_provider.viewlets:
                action_config = request.registry.queryMultiAdapter((action, request),
                                                                   IUIConfiguration)
                if action_config is not None:
                    actions.append(action_config.to_ui_config().get('props'))
            if actions:
                result['actions'] = actions
        if IImageFile.providedBy(file):
            target = widget.get_thumbnail_target()
            if target is not None:
                translate = request.localizer.translate
                result['thumbnail_tooltip'] = translate(_("File preview"))
                result['thumbnail_action'] = {
                    'type': 'modal',
                    'target': target
                }
        return result


@adapter_config(required=(IFileWidget, IAdminLayer),
                provides=IUIConfiguration)
class FileWidgetUIConfiguration(BaseWidgetUIConfiguration):
    """File widget UI configuration"""

    widget_type = 'form.file'

    def to_ui_config(self, **kwargs):
        widget = self.context
        value = widget.current_value
        if value:
            file_config = None
            configuration = widget.request.registry.queryMultiAdapter((value, widget.request),
                                                                      IUIConfiguration)
            if configuration is not None:
                file_config = configuration.to_ui_config(widget=widget, **kwargs)
            return merge_dict({
                'default_value': file_config
            }, super().to_ui_config(**kwargs))
        else:
            return super().to_ui_config(**kwargs)


@adapter_config(required=(IHTMLWidget, IAdminLayer),
                provides=IUIConfiguration)
class HTMLWidgetUIConfiguration(BaseWidgetUIConfiguration):
    """HTML widget UI configuration"""

    widget_type = 'form.tinymce'

    def to_ui_config(self, **kwargs):
        widget = self.context
        editor_data = widget.get_editor_data(dump=False) or {}
        if widget.mode != INPUT_MODE:
            editor_data['toolbar'] = False
        if 'plugins' in editor_data:
            editor_data['plugins'] = editor_data['plugins'].split(' ')
        return merge_dict({
            'props': editor_data
        }, super().to_ui_config(**kwargs))


@adapter_config(required=(IHTTPMethodWidget, IAdminLayer),
                provides=IUIConfiguration)
class HTTPMethodWidgetUIConfiguration(BaseWidgetUIConfiguration):
    """HTTP method widget UI configuration"""

    widget_type = 'form.http-method-url'

    def to_ui_config(self, **kwargs):
        widget = self.context
        verb, url = widget.value or (None, None)
        result = super().to_ui_config(**kwargs)
        result['default_value'] = {
            'verb': verb,
            'url': url
        }
        return result


@adapter_config(required=(IColorWidget, IAdminLayer),
                provides=IUIConfiguration)
class ColorWidgetUIConfiguration(BaseWidgetUIConfiguration):
    """Color widget UI configuration"""

    widget_type = 'form.color'


@adapter_config(required=(IBootstrapDevicesBooleanWidget, IAdminLayer),
                provides=IUIConfiguration)
class BootstrapDevicesBooleanWidgetUIConfiguration(BaseWidgetUIConfiguration):
    """Bootstrap devices boolean widget UI configuration"""

    widget_type = 'form.bootstrap-devices'

    def to_ui_config(self, **kwargs):
        return merge_dict({
            'default_value': self.context.value
        }, super().to_ui_config(**kwargs))


@adapter_config(required=(IBootstrapThumbnailsSelectionWidget, IAdminLayer),
                provides=IUIConfiguration)
class BootstrapThumbnailsSelectionWidgetUIConfiguration(BaseWidgetUIConfiguration):
    """Bootstrap thumbnails selection widget UI configuration"""

    widget_type = 'form.bootstrap-thumbnails'

    def to_ui_config(self, **kwargs):
        widget = self.context
        field = widget.field
        request = self.request
        translate = request.localizer.translate
        if field.change_selection and field.change_width:
            mode = 'both'
        elif field.change_selection:
            mode = 'selection'
        else:
            mode = 'cols'
        options = [
            {
                'value': thumbnail.value,
                'label': translate(thumbnail.title),
            }
            for thumbnail in widget.thumbnails_selections
        ]
        values = {}
        for device in BOOTSTRAP_SIZES:
            selection = widget.display_value.get(device)
            if IBootstrapThumbnailSelection.providedBy(selection):
                selection = selection.to_json()
            values[device] = selection
        return merge_dict({
            'props': {
                'mode': mode,
                'options': options
            },
            'default_value': values
        }, super().to_ui_config(**kwargs))
