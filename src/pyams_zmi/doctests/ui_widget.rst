==========================
PyAMS_zmi.ui.widget module
==========================

This module provides UI configurations for form widgets; these configurations are used to
convert any widget to a JSON structure which can be used by MyAMS.js React components.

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

    >>> from functools import partial
    >>> from zope.i18n.locales import locales
    >>> from zope.interface import Interface, alsoProvides, implementer
    >>> from zope.schema import Bool, Choice, Date, Datetime, List, Object, Password, Set, \
    ...     Text, TextLine, Time
    >>> from zope.schema.vocabulary import SimpleTerm, SimpleVocabulary, getVocabularyRegistry
    >>> from myams_js.interfaces import IUIConfiguration
    >>> from pyams_form.field import Fields
    >>> from pyams_skin.schema import BootstrapDevicesBooleanField, \
    ...     BootstrapThumbnailsSelectionField
    >>> from pyams_skin.widget.list import OrderedListFieldWidget
    >>> from pyams_skin.widget.text import TextCopyFieldWidget
    >>> from pyams_utils.interfaces.data import IObjectData
    >>> from pyams_utils.request import get_param
    >>> from pyams_utils.schema import ColorField, DatesRangeField, DatetimesRangeField, \
    ...     HTMLField, HTTPMethodField
    >>> from pyams_zmi.form import AdminEditForm
    >>> from pyams_zmi.interfaces import IAdminLayer

Bootstrap thumbnails selection widgets rely on a thumbnails vocabulary, which is provided by
PyAMS_file package:

    >>> getVocabularyRegistry().register('pyams_file.image.thumbnailers',
    ...     lambda context: SimpleVocabulary([SimpleTerm('pano', title='Panoramic'),
    ...                                       SimpleTerm('square', title='Square')]))

    >>> letters = SimpleVocabulary([SimpleTerm('a', title='Letter A'),
    ...                             SimpleTerm('b', title='Letter B'),
    ...                             SimpleTerm('c', title='Letter C')])

    >>> class ISub(Interface):
    ...     title = TextLine(title='Sub title', required=False)

    >>> @implementer(ISub)
    ... class Sub:
    ...     title = 'sub'

    >>> class IContent(Interface):
    ...     text = TextLine(title='Text', description='Field help', required=True)
    ...     copy = TextLine(title='Copy', required=False)
    ...     password = Password(title='Password', required=False)
    ...     body = Text(title='Body', required=False)
    ...     code = Text(title='Code', required=False)
    ...     active = Bool(title='Active?', required=False)
    ...     choice = Choice(title='Choice', values=('a', 'b'), required=False)
    ...     multi = Set(title='Multi', value_type=Choice(values=('a', 'b')), required=False)
    ...     ordered = List(title='Ordered', value_type=Choice(values=('a', 'b')), required=False)
    ...     items = List(title='Items', value_type=Choice(vocabulary=letters), required=False)
    ...     date = Date(title='Date', required=False)
    ...     time = Time(title='Time', required=False)
    ...     datetime = Datetime(title='Datetime', required=False)
    ...     dates = DatesRangeField(title='Dates', required=False)
    ...     datetimes = DatetimesRangeField(title='Datetimes', required=False)
    ...     color = ColorField(title='Color', required=False)
    ...     html = HTMLField(title='HTML', required=False)
    ...     method = HTTPMethodField(title='Method', required=False)
    ...     devices = BootstrapDevicesBooleanField(title='Devices', required=False, default=True)
    ...     thumbs = BootstrapThumbnailsSelectionField(title='Thumbnails', required=False,
    ...                                                default_width=6, change_width=False)
    ...     sub = Object(title='Sub-object', schema=ISub, required=False)

    >>> @implementer(IContent)
    ... class Content:
    ...     __name__ = ''
    ...     __parent__ = None
    >>> for name in IContent:
    ...     setattr(Content, name, None)

    >>> content = Content()
    >>> content.text = 'value'
    >>> content.items = ['c', 'a']
    >>> content.method = ('POST', 'http://localhost/api')
    >>> content.sub = Sub()

Multi-widgets require the *get_param* request method with all its arguments:

    >>> def new_request(**kwargs):
    ...     request = DummyRequest(context=content, **kwargs)
    ...     request.locale = locales.getLocale('en')
    ...     request.get_param = partial(get_param, request)
    ...     alsoProvides(request, IAdminLayer)
    ...     return request

    >>> request = new_request()

    >>> class EditForm(AdminEditForm):
    ...     fields = Fields(IContent)
    ...     fields['copy'].widget_factory = TextCopyFieldWidget
    ...     fields['items'].widget_factory = OrderedListFieldWidget
    ...
    ...     def update_widgets(self, prefix=None):
    ...         super().update_widgets(prefix)
    ...         code = self.widgets['code']
    ...         code.widget_css_class = 'editor height-100'
    ...         code.object_data = {'ams-filename': 'code.py'}

    >>> form = EditForm(content, request)
    >>> form.update()

    >>> def get_config(widget, **kwargs):
    ...     configuration = config.registry.queryMultiAdapter((widget, request), IUIConfiguration)
    ...     return configuration.to_ui_config(**kwargs)


Getting widget configuration
----------------------------

The *get_widget_configuration* function can be used to get configuration of a form widget,
eventually merged with a provided source; source values have priority over widget configuration
values:

    >>> from pyams_zmi.ui.widget import get_widget_configuration

    >>> pprint(get_widget_configuration(form, 'text'))
    {'default_value': 'value',
     'disabled': None,
     'field_cols': None,
     'label': 'Text',
     'label_cols': None,
     'mode': 'input',
     'name': 'form.widgets.text',
     'props': {'description': 'Field help',
               'input_class_name': 'text-widget required textline-field'},
     'read_only': False,
     'required': True,
     'type': 'form.text'}

    >>> pprint(get_widget_configuration(form, 'text', {'props': {'autofocus': True},
    ...                                                'label': 'Old label'}))
    {'default_value': 'value',
     ...
     'label': 'Old label',
     ...
     'props': {'autofocus': True,
               'description': 'Field help',
               'input_class_name': 'text-widget required textline-field'},
     ...}

    >>> get_widget_configuration(form, 'missing') is None
    True


Base widgets configuration
--------------------------

A widget title is used as description, instead of field description:

    >>> widget = form.widgets['text']
    >>> widget.title = 'Widget title'
    >>> get_config(widget)['props']['description']
    'Widget title'
    >>> widget.title = None

Readonly widgets and custom CSS classes are also handled:

    >>> widget.readonly = 'readonly'
    >>> widget.label_css_class = 'col-3'
    >>> widget.input_css_class = 'col-9'
    >>> result = get_config(widget)
    >>> result['read_only'], result['label_cols'], result['field_cols']
    (True, 'col-3', 'col-9')
    >>> widget.readonly = None
    >>> widget.label_css_class = widget.input_css_class = None

Widgets prefix and suffix can be any object for which a UI configuration is registered;
configuration is always converted to a list:

    >>> class Addon:
    ...     def __init__(self, label):
    ...         self.label = label

    >>> class AddonUIConfiguration:
    ...     def __init__(self, context, request):
    ...         self.context = context
    ...     def to_ui_config(self, **kwargs):
    ...         if self.context.label == 'many':
    ...             return [{'text': 'first'}, {'text': 'second'}]
    ...         return {'text': self.context.label}
    >>> config.registry.registerAdapter(AddonUIConfiguration, (Addon, IAdminLayer),
    ...                                 IUIConfiguration)

    >>> widget.prefix = Addon('€')
    >>> widget.suffix = Addon('many')
    >>> result = get_config(widget)
    >>> result['prefix']
    [{'text': '€'}]
    >>> result['suffix']
    [{'text': 'first'}, {'text': 'second'}]

Objects without UI configuration are ignored:

    >>> widget.prefix = object()
    >>> widget.suffix = None
    >>> 'prefix' in get_config(widget), 'suffix' in get_config(widget)
    (False, False)
    >>> del widget.prefix
    >>> del widget.suffix

    >>> config.registry.unregisterAdapter(AddonUIConfiguration, (Addon, IAdminLayer),
    ...                                   IUIConfiguration)
    True


Text widgets
------------

Text copy widgets are rendered as an input group containing a "copy" button:

    >>> pprint(get_config(form.widgets['copy']))
    {'default_value': '',
     'label': 'Copy',
     'name': 'form.widgets.copy',
     'props': {'buttons': [{'action': {'custom_type': 'clipboard.copy',
                                       'type': 'custom'},
                            'icon': 'fa6/FaRegClipboard',
                            'title': 'Copy to clipboard',
                            'type': 'button',
                            'variant': 'secondary'}],
               'description': None,
               'inner_field': {'default_value': '',
                               'disabled': None,
                               'field_cols': None,
                               'label': 'Copy',
                               'label_cols': None,
                               'mode': 'input',
                               'name': 'form.widgets.copy',
                               'props': {'input_class_name': 'text-widget '
                                                             'textline-field'},
                               'required': False,
                               'type': 'form.text'}},
     'read_only': False,
     'type': 'form.input-group'}

    >>> result = get_config(form.widgets['password'])
    >>> result['type'], result['name'], result['default_value']
    ('form.password', 'form.widgets.password', '')

Text area widgets are rendered as a simple text area, or as a code editor if their CSS class
contains "editor":

    >>> result = get_config(form.widgets['body'])
    >>> result['type']
    'form.textarea'
    >>> pprint(result['props'])
    {'description': None, 'input_class_name': 'textarea-widget text-field', 'rows': None}

    >>> form.widgets['body'].rows = 10
    >>> get_config(form.widgets['body'])['props']['rows']
    10

    >>> result = get_config(form.widgets['code'])
    >>> result['type'], result['props']['filename']
    ('form.ace-editor', 'code.py')

    >>> form.widgets['code'].object_data = {}
    >>> 'filename' in get_config(form.widgets['code'])['props']
    False


Check box widgets
-----------------

    >>> pprint(get_config(form.widgets['active']))
    {'default_value': False,
     'disabled': None,
     'label': ' ',
     'mode': 'input',
     'name': 'form.widgets.active',
     'props': {'description': None,
               'empty_marker': True,
               'switch_label': 'Active?',
               'value': 'selected'},
     'readonly': None,
     'required': False,
     'type': 'form.checkbox'}


Select widgets
--------------

Select widgets are rendered as React select components:

    >>> pprint(get_config(form.widgets['choice']))
    {'default_value': [],
     'disabled': None,
     'field_cols': None,
     'label': 'Choice',
     'label_cols': None,
     'mode': 'input',
     'name': 'form.widgets.choice',
     'options': [{'label': 'No value', 'value': '--NOVALUE--'},
                 {'label': 'a', 'value': 'a'},
                 {'label': 'b', 'value': 'b'}],
     'placeholder': 'Select a value...',
     'props': {'description': None,
               'empty_marker': True,
               'empty_value': '--NOVALUE--',
               'input_class_name': 'select-widget choice-field',
               'is_multi': False,
               'is_searchable': True,
               'load_options_url': None},
     'read_only': False,
     'required': False,
     'type': 'form.react-select'}

The first selected value is used as default value of single select widgets:

    >>> widget = form.widgets['choice']
    >>> widget.value = ['b']
    >>> get_config(widget)['default_value']
    'b'

Selects with "tags" option allow creation of new values:

    >>> alsoProvides(widget, IObjectData)
    >>> widget.object_data = {'ams-select2-options': {'tags': True}}
    >>> get_config(widget)['props']['is_creatable']
    True

In display mode, the "no value" message is used as placeholder:

    >>> from pyams_form.interfaces import DISPLAY_MODE
    >>> widget.mode = DISPLAY_MODE
    >>> widget.no_value_message = 'Nothing selected'
    >>> get_config(widget)['placeholder']
    'Nothing selected'

    >>> result = get_config(form.widgets['multi'])
    >>> result['props']['is_multi'], result['options']
    (True, [{'value': 'a', 'label': 'a'}, {'value': 'b', 'label': 'b'}])

Ordered select widgets are sortable:

    >>> result = get_config(form.widgets['ordered'])
    >>> result['type'], result['props']['is_multi'], result['props']['is_sortable']
    ('form.react-select', True, True)

Ordered list widgets only display selected values:

    >>> pprint(get_config(form.widgets['items']))
    {'default_value': ['c', 'a'],
     'disabled': None,
     'field_cols': None,
     'label': 'Items',
     'label_cols': None,
     'mode': 'input',
     'name': 'form.widgets.items',
     'options': [{'label': 'Letter C', 'value': 'c'},
                 {'label': 'Letter A', 'value': 'a'}],
     'props': {'description': None, 'input_class_name': None, 'separator': ';'},
     'read_only': False,
     'required': False,
     'type': 'form.sortable-list'}


Dates widgets
-------------

    >>> [(get_config(form.widgets[name])['type'],
    ...   get_config(form.widgets[name])['props'].get('with_time'))
    ...  for name in ('date', 'time', 'datetime', 'dates', 'datetimes')]
    [('form.date', None), ('form.time', None), ('form.datetime', None), ('form.datetime-range', None), ('form.datetime-range', True)]


Other widgets
-------------

    >>> result = get_config(form.widgets['color'])
    >>> result['type'], result['name']
    ('form.color', 'form.widgets.color')

HTTP method widgets value is converted to a mapping:

    >>> result = get_config(form.widgets['method'])
    >>> result['type'], result['default_value']
    ('form.http-method-url', {'verb': 'POST', 'url': 'http://localhost/api'})

    >>> form.widgets['method'].value = None
    >>> get_config(form.widgets['method'])['default_value']
    {'verb': None, 'url': None}

HTML widgets are using TinyMCE editor, which configuration is provided as props:

    >>> widget = form.widgets['html']
    >>> result = get_config(widget)
    >>> result['type'], result['props']
    ('form.tinymce', {'input_class_name': 'textarea-widget htmlfield-field', 'description': None})

    >>> widget.editor_configuration = {'menubar': False, 'plugins': 'lists link'}
    >>> pprint(get_config(widget)['props'])
    {'description': None,
     'input_class_name': 'textarea-widget htmlfield-field',
     'menubar': False,
     'plugins': ['lists', 'link']}

The toolbar is hidden in display mode:

    >>> widget.editor_configuration = {}
    >>> widget.mode = DISPLAY_MODE
    >>> get_config(widget)['props']['toolbar']
    False


Bootstrap widgets
-----------------

    >>> result = get_config(form.widgets['devices'])
    >>> result['type']
    'form.bootstrap-devices'
    >>> pprint(result['default_value'])
    {'lg': True, 'md': True, 'sm': True, 'xl': True, 'xs': True}

Bootstrap thumbnails selection widgets mode depends on field properties:

    >>> widget = form.widgets['thumbs']
    >>> result = get_config(widget)
    >>> result['type']
    'form.bootstrap-thumbnails'
    >>> pprint(result['props'])
    {'description': None,
     'input_class_name': None,
     'mode': 'selection',
     'options': [{'label': 'Panoramic', 'value': 'pano'},
                 {'label': 'Square', 'value': 'square'}]}
    >>> pprint(result['default_value'])
    {'lg': {'cols': 6, 'selection': None},
     'md': {'cols': 6, 'selection': None},
     'sm': {'cols': 6, 'selection': None},
     'xl': {'cols': 6, 'selection': None},
     'xs': {'cols': 6, 'selection': None}}

    >>> widget.field.change_width = True
    >>> get_config(widget)['props']['mode']
    'both'
    >>> widget.field.change_selection = False
    >>> get_config(widget)['props']['mode']
    'cols'


Object widgets
--------------

Object widgets are rendered as a fieldset, containing sub-widgets and an empty marker:

    >>> pprint(get_config(form.widgets['sub']))
    {'fieldset': {'collapsible': False,
                  'content': [{'default_value': 'sub',
                               'disabled': None,
                               'field_cols': None,
                               'label': 'Sub title',
                               'label_cols': None,
                               'mode': 'input',
                               'name': 'form.widgets.sub.widgets.title',
                               'props': {'description': None,
                                         'input_class_name': 'text-widget '
                                                             'textline-field'},
                               'read_only': False,
                               'required': False,
                               'type': 'form.text'},
                              {'default_value': 1,
                               'mode': 'hidden',
                               'name': 'form.widgets.sub-empty-marker',
                               'type': 'text'}],
                  'legend': 'Sub-object',
                  'mode': 'input'},
     'sub_form_type': 'fieldset'}


File widgets
------------

File widgets without value are rendered as simple file inputs:

    >>> from pyams_file.interfaces import IFile, IImageFile
    >>> from pyams_form.interfaces import INPUT_MODE
    >>> from pyams_form.interfaces.widget import IFileWidget

    >>> class FileField:
    ...     description = None

    >>> @implementer(IFileWidget)
    ... class FileWidget:
    ...     name = 'form.widgets.data'
    ...     label = 'Data'
    ...     mode = INPUT_MODE
    ...     required = False
    ...     disabled = None
    ...     value = None
    ...     klass = 'file-widget'
    ...     title = None
    ...     field = FileField()
    ...     current_value = None
    ...     thumbnail_target = None
    ...     def __init__(self, request):
    ...         self.request = request
    ...     def get_thumbnail(self):
    ...         return 'http://example.com/++thumb++data'
    ...     def get_thumbnail_target(self):
    ...         return self.thumbnail_target

    >>> file_widget = FileWidget(request)
    >>> pprint(get_config(file_widget))
    {'default_value': None,
     'disabled': None,
     'field_cols': None,
     'label': 'Data',
     'label_cols': None,
     'mode': 'input',
     'name': 'form.widgets.data',
     'props': {'description': None, 'input_class_name': 'file-widget'},
     'read_only': False,
     'required': False,
     'type': 'form.file'}

When a file is defined, its properties are added to widget configuration:

    >>> @implementer(IFile)
    ... class File:
    ...     __name__ = 'data'
    ...     __parent__ = content
    ...     filename = 'doc.pdf'
    ...     content_type = 'application/pdf'
    ...     def get_size(self):
    ...         return 1024

    >>> file_widget.current_value = File()
    >>> pprint(get_config(file_widget)['default_value'])
    {'delete_field_name': 'form.widgets.data__deleted',
     'delete_value': True,
     'download_url': 'http://example.com/data?dl=1&_=...',
     'file_name': 'doc.pdf',
     'mime_type': 'application/pdf',
     'show_input': True,
     'size': 1024,
     'thumbnail_url': 'http://example.com/++thumb++data'}

Files configuration can also be used without widget:

    >>> pprint(get_config(File()))
    {'delete_field_name': 'data__deleted',
     'delete_value': True,
     'download_url': 'http://example.com/data?dl=1&_=...',
     'file_name': 'doc.pdf',
     'mime_type': 'application/pdf',
     'show_input': False,
     'size': 1024,
     'thumbnail_url': None}

Images can provide a preview action:

    >>> image = File()
    >>> alsoProvides(image, IImageFile)
    >>> file_widget.current_value = image
    >>> 'thumbnail_action' in get_config(file_widget)['default_value']
    False

    >>> file_widget.thumbnail_target = 'http://example.com/data/preview.html'
    >>> result = get_config(file_widget)['default_value']
    >>> result['thumbnail_tooltip'], result['thumbnail_action']
    ('File preview', {'type': 'modal', 'target': 'http://example.com/data/preview.html'})

Files actions are provided by a "pyams.context_actions" content provider:

    >>> from zope.contentprovider.interfaces import IContentProvider

    >>> class Action:
    ...     pass

    >>> class ActionUIConfiguration:
    ...     def __init__(self, context, request):
    ...         pass
    ...     def to_ui_config(self, **kwargs):
    ...         return {'component': 'ui.button', 'props': {'label': 'Rename'}}
    >>> config.registry.registerAdapter(ActionUIConfiguration, (Action, IAdminLayer),
    ...                                 IUIConfiguration)

    >>> class ActionsProvider:
    ...     def __init__(self, context, request, view):
    ...         self.viewlets = []
    ...     def update(self):
    ...         self.viewlets = [Action(), object()]
    >>> config.registry.registerAdapter(ActionsProvider, (IFile, IAdminLayer, Interface),
    ...                                 IContentProvider, name='pyams.context_actions')

    >>> get_config(file_widget)['default_value']['actions']
    [{'label': 'Rename'}]

    >>> config.registry.unregisterAdapter(ActionsProvider, (IFile, IAdminLayer, Interface),
    ...                                   IContentProvider, name='pyams.context_actions')
    True
    >>> config.registry.unregisterAdapter(ActionUIConfiguration, (Action, IAdminLayer),
    ...                                   IUIConfiguration)
    True


Tests cleanup:

    >>> getVocabularyRegistry().register('pyams_file.image.thumbnailers', None)
    >>> tearDown()
