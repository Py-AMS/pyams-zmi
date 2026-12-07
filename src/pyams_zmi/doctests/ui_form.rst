========================
PyAMS_zmi.ui.form module
========================

This module provides UI configurations for management forms, including their groups, sub-forms,
tab-forms, switchers and checkers.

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

    >>> from zope.i18n.locales import locales
    >>> from zope.interface import Interface, alsoProvides, implementer
    >>> from zope.schema import Bool, TextLine
    >>> from zope.schema.fieldproperty import FieldProperty
    >>> from myams_js.interfaces import IUIConfiguration
    >>> from pyams_form.field import Fields
    >>> from pyams_zmi.interfaces import IAdminLayer

    >>> class IContent(Interface):
    ...     name = TextLine(title='Name', required=True)
    ...     description = TextLine(title='Description', required=False)
    ...     active = Bool(title='Active?', required=False)

    >>> @implementer(IContent)
    ... class Content:
    ...     __name__ = ''
    ...     __parent__ = None
    ...     name = FieldProperty(IContent['name'])
    ...     description = FieldProperty(IContent['description'])
    ...     active = FieldProperty(IContent['active'])

    >>> content = Content()
    >>> content.name = 'My content'

    >>> def new_request(**kwargs):
    ...     request = DummyRequest(context=content, **kwargs)
    ...     request.locale = locales.getLocale('en')
    ...     alsoProvides(request, IAdminLayer)
    ...     return request

    >>> request = new_request()


Admin edit forms
----------------

Admin add and edit forms are rendered as cards containing a dynamic form:

    >>> from pyams_zmi.form import AdminEditForm

    >>> class EditForm(AdminEditForm):
    ...     title = 'Edit content'
    ...     legend = 'Properties'
    ...     fields = Fields(IContent).select('name', 'description')

    >>> form = EditForm(content, request)
    >>> form.update()

    >>> configuration = config.registry.queryMultiAdapter((form, request), IUIConfiguration)
    >>> configuration
    <pyams_zmi.ui.form.AdminEditFormUIConfiguration object at 0x...>

    >>> result = configuration.to_ui_config()
    >>> [item['component'] for item in result['content']]
    ['ui.html', 'ui.card']

    >>> card = result['content'][-1]
    >>> card.props.title
    'Edit content'
    >>> [item['component'] for item in card.children]
    ['form.dynamic']

    >>> form_config = card.children[0].props.config
    >>> form_config['id']
    'form_...'
    >>> form_config['mode'], form_config['method'], form_config['action']
    ('input', 'post', 'http://example.com')

Form widgets are included into a fieldset:

    >>> fieldset = form_config['content'][0]
    >>> fieldset['sub_form_type']
    'fieldset'
    >>> fieldset['fieldset']['legend']
    'Properties'
    >>> fieldset['fieldset']['collapsible']
    False
    >>> [(widget['type'], widget['name']) for widget in fieldset['fieldset']['content']]
    [('form.text', 'form.widgets.name'), ('form.text', 'form.widgets.description')]

Form buttons are also converted:

    >>> pprint([dict(button) for button in form_config['buttons']])
    [{'class_name': 'submit-widget submitbutton-field',
      'label': 'Apply',
      'name': 'form.buttons.apply',
      'type': 'submit',
      'value': 'Apply',
      'variant': 'primary'},
     {'class_name': 'submit-widget resetbutton-field',
      'label': 'Reset',
      'name': 'form.buttons.cancel',
      'type': 'reset',
      'value': 'Reset',
      'variant': 'light'}]

A custom button UI configuration can be registered for a given form and action name:

    >>> from myams_js.ui import UIComponentConfigurator
    >>> class ApplyButtonUIConfiguration:
    ...     def __init__(self, context, request, form):
    ...         self.form = form
    ...     def to_ui_config(self, **kwargs):
    ...         return {'type': 'submit', 'name': 'custom'}
    >>> config.registry.registerAdapter(ApplyButtonUIConfiguration,
    ...                                 (IContent, IAdminLayer, EditForm), IUIConfiguration,
    ...                                 name='apply')
    >>> configuration.get_buttons_configuration()[0]
    {'type': 'submit', 'name': 'custom'}
    >>> config.registry.unregisterAdapter(ApplyButtonUIConfiguration,
    ...                                   (IContent, IAdminLayer, EditForm), IUIConfiguration,
    ...                                   name='apply')
    True

If the form has a *back_url* attribute, a backward icon is added to the card header:

    >>> form.back_url = None
    >>> card = configuration.to_ui_config()['content'][-1]
    >>> card.props.prefix[0]['props']['action']
    {'type': 'redirect', 'target': '/admin'}


Widgets configurations
----------------------

Widgets configurations can be overridden by named adapters; the first lookup is done using
the field name and the widget mode:

    >>> widget = form.widgets['name']
    >>> class NameWidgetUIConfiguration:
    ...     def __init__(self, *args):
    ...         pass
    ...     def to_ui_config(self, **kwargs):
    ...         return {'type': 'form.custom', 'name': 'name'}

    >>> config.registry.registerAdapter(NameWidgetUIConfiguration,
    ...                                 (IContent, IAdminLayer, EditForm), IUIConfiguration,
    ...                                 name='name::input')
    >>> configuration.get_widget_config(widget)
    {'type': 'form.custom', 'name': 'name'}
    >>> config.registry.unregisterAdapter(NameWidgetUIConfiguration,
    ...                                   (IContent, IAdminLayer, EditForm), IUIConfiguration,
    ...                                   name='name::input')
    True

Another lookup is done using the field name only:

    >>> config.registry.registerAdapter(NameWidgetUIConfiguration,
    ...                                 (IContent, IAdminLayer, EditForm), IUIConfiguration,
    ...                                 name='name')
    >>> configuration.get_widget_config(widget)
    {'type': 'form.custom', 'name': 'name'}
    >>> config.registry.unregisterAdapter(NameWidgetUIConfiguration,
    ...                                   (IContent, IAdminLayer, EditForm), IUIConfiguration,
    ...                                   name='name')
    True

And another one is based on the form and on the field name:

    >>> config.registry.registerAdapter(NameWidgetUIConfiguration,
    ...                                 (EditForm, IAdminLayer), IUIConfiguration,
    ...                                 name='name')
    >>> configuration.get_widget_config(widget)
    {'type': 'form.custom', 'name': 'name'}
    >>> config.registry.unregisterAdapter(NameWidgetUIConfiguration,
    ...                                   (EditForm, IAdminLayer), IUIConfiguration,
    ...                                   name='name')
    True

Additional UI data can be provided by an *IUIData* adapter, and are merged into widget
configuration:

    >>> from myams_js.interfaces import IUIData
    >>> class NameWidgetUIData:
    ...     def __init__(self, widget, request, form):
    ...         self.ui_data = {'props': {'placeholder': 'Enter name'}}
    >>> config.registry.registerAdapter(NameWidgetUIData,
    ...                                 (Interface, IAdminLayer, EditForm), IUIData)
    >>> pprint(configuration.get_widget_config(widget)['props'])
    {'description': None,
     'input_class_name': 'text-widget required textline-field',
     'placeholder': 'Enter name'}
    >>> config.registry.unregisterAdapter(NameWidgetUIData,
    ...                                   (Interface, IAdminLayer, EditForm), IUIData)
    True

Widgets without UI configuration are replaced by a generic configuration:

    >>> class UnknownWidget:
    ...     name = 'form.widgets.unknown'
    ...     mode = 'input'
    ...     context = content
    ...     form = form
    ...     field = IContent['name']

    >>> unknown = UnknownWidget()
    >>> configuration.get_widget_config(unknown) is None
    True

    >>> configuration.get_widgets = lambda: iter([unknown])
    >>> configuration.get_base_widgets_config()
    ([{'type': 'ui.widget::UnknownWidget', 'name': 'form.widgets.unknown'}], False)
    >>> del configuration.get_widgets

Frame and legend can be ignored using custom arguments:

    >>> from pyams_zmi.ui.form import MYAMS_IGNORE_FRAME_KEY, MYAMS_IGNORE_LEGEND_KEY

    >>> result = []
    >>> configuration.get_widgets_config(result, **{MYAMS_IGNORE_LEGEND_KEY: True})
    >>> result[0]['fieldset']['legend'] is None
    True

    >>> result = []
    >>> configuration.get_widgets_config(result, **{MYAMS_IGNORE_FRAME_KEY: True})
    >>> [widget['name'] for widget in result]
    ['form.widgets.name', 'form.widgets.description']


Admin display forms
-------------------

Display forms don't have any action or button:

    >>> from pyams_zmi.form import AdminDisplayForm

    >>> class DisplayForm(AdminDisplayForm):
    ...     title = 'Display content'
    ...     fields = Fields(IContent).select('name')

    >>> form = DisplayForm(content, request)
    >>> form.update()
    >>> configuration = config.registry.queryMultiAdapter((form, request), IUIConfiguration)
    >>> configuration
    <pyams_zmi.ui.form.AdminDisplayFormUIConfiguration object at 0x...>
    >>> configuration.get_buttons_configuration()
    []

    >>> form_config = configuration.to_ui_config()['content'][-1].children[0].props.config
    >>> sorted(form_config.keys())
    ['content', 'id', 'mode']
    >>> form_config['mode']
    'display'
    >>> [(widget['mode'], widget['name'], widget['default_value'])
    ...  for widget in form_config['content'][0]['fieldset']['content']]
    [('display', 'form.widgets.name', 'My content')]


Modal forms
-----------

Modal forms are not displayed into a card, and are using a modal configuration:

    >>> from pyams_zmi.form import AdminModalEditForm

    >>> class ModalEditForm(AdminModalEditForm):
    ...     title = 'Modal form'
    ...     fields = Fields(IContent).select('name')

    >>> form = ModalEditForm(content, request)
    >>> form.update()
    >>> configuration = config.registry.queryMultiAdapter((form, request), IUIConfiguration)
    >>> result = configuration.to_ui_config()
    >>> result['title'], result['title_format'], result['size']
    ('Modal form', 'html', 'lg')
    >>> [item['component'] for item in result['content']]
    ['form.dynamic']
    >>> [button['type'] for button in result['content'][0].props.config['buttons']]
    ['submit', 'cancel']

The modal configuration is provided by a dedicated adapter; its title is only available for
forms:

    >>> from myams_js.interfaces import IModalUIConfiguration
    >>> from pyams_skin.interfaces.view import IModalPage

    >>> @implementer(IModalPage)
    ... class ModalPage:
    ...     title = 'Modal page'
    ...     modal_class = 'modal-xl'

    >>> modal_config = config.registry.queryMultiAdapter((ModalPage(), request), IModalUIConfiguration)
    >>> modal_config
    <pyams_zmi.ui.form.ModalPageUIConfiguration object at 0x...>
    >>> pprint(modal_config.to_ui_config())
    {'size': 'xl', 'title': '--', 'title_format': 'html'}


Form groups
-----------

Groups are rendered as fieldsets; widgets frame is ignored:

    >>> from pyams_form.group import Group
    >>> from pyams_zmi.form import AdminEditForm

    >>> class ContentGroup(Group):
    ...     legend = 'Group legend'
    ...     fields = Fields(IContent).select('description')

    >>> class GroupEditForm(AdminEditForm):
    ...     title = 'Edit content'
    ...     fields = Fields(IContent).select('name')
    ...     _groups = (ContentGroup,)

    >>> form = GroupEditForm(content, request)
    >>> form.update()
    >>> configuration = config.registry.queryMultiAdapter((form, request), IUIConfiguration)
    >>> form_content = configuration.get_form_configuration().props.config['content']
    >>> len(form_content)
    2
    >>> group_config = form_content[1]
    >>> 'id' in group_config
    False
    >>> group_config['sub_form_type']
    'fieldset'
    >>> fieldset = group_config['fieldset']
    >>> fieldset['legend'], fieldset['mode'], fieldset['collapsible']
    ('Group legend', 'input', False)
    >>> [widget['name'] for widget in fieldset['content']]
    ['form.widgets.description']

    >>> group = form.groups[0]
    >>> configuration = config.registry.queryMultiAdapter((group, request), IUIConfiguration)
    >>> configuration
    <pyams_zmi.ui.form.FormGroupUIConfiguration object at 0x...>

A group ID is only defined if it's not the same as the parent form ID:

    >>> group.prefix = 'group.'
    >>> configuration.to_ui_config()['id']
    'group_...'


Form group switchers
--------------------

Group switchers are rendered as collapsible fieldsets:

    >>> from pyams_zmi.form import FormGroupSwitcher

    >>> class ContentGroupSwitcher(FormGroupSwitcher):
    ...     legend = 'Switcher legend'
    ...     fields = Fields(IContent).select('description')

    >>> class SwitcherEditForm(AdminEditForm):
    ...     title = 'Edit content'
    ...     fields = Fields(IContent).select('name')
    ...     _groups = (ContentGroupSwitcher,)

    >>> form = SwitcherEditForm(content, request)
    >>> form.update()
    >>> switcher = form.groups[0]
    >>> configuration = config.registry.queryMultiAdapter((switcher, request), IUIConfiguration)
    >>> configuration
    <pyams_zmi.ui.form.FormGroupSwitcherUIConfiguration object at 0x...>
    >>> result = configuration.to_ui_config()
    >>> 'id' in result
    False
    >>> fieldset = result['fieldset']
    >>> fieldset['legend'], fieldset['collapsible'], fieldset['collapsed']
    ('Switcher legend', True, True)
    >>> [widget['name'] for widget in fieldset['content']]
    ['form.widgets.description']

Switcher is opened if a field value is defined:

    >>> content.description = 'Description'
    >>> form = SwitcherEditForm(content, request)
    >>> form.update()
    >>> configuration = config.registry.queryMultiAdapter((form.groups[0], request), IUIConfiguration)
    >>> configuration.to_ui_config()['fieldset']['collapsed']
    False


Form group checkers
-------------------

Group checkers are using a checkbox to display or hide a fieldset; checker widget is not
included into fieldset content:

    >>> from pyams_zmi.form import FormGroupChecker

    >>> class ContentGroupChecker(FormGroupChecker):
    ...     fields = Fields(IContent).select('active', 'description')

    >>> class CheckerEditForm(AdminEditForm):
    ...     title = 'Edit content'
    ...     fields = Fields(IContent).select('name')
    ...     _groups = (ContentGroupChecker,)

    >>> form = CheckerEditForm(content, request)
    >>> form.update()
    >>> checker = form.groups[0]
    >>> configuration = config.registry.queryMultiAdapter((checker, request), IUIConfiguration)
    >>> configuration
    <pyams_zmi.ui.form.FormGroupCheckerUIConfiguration object at 0x...>
    >>> result = configuration.to_ui_config()
    >>> 'id' in result
    False
    >>> fieldset = result['fieldset']
    >>> fieldset['legend'], fieldset['collapsible']
    ('Active?', True)
    >>> fieldset['switch_field_name'], fieldset['switch_value'], fieldset['switch_checked']
    ('form.widgets.active', 'selected', False)
    >>> [widget['name'] for widget in fieldset['content']]
    ['form.widgets.description']

    >>> content.active = True
    >>> form = CheckerEditForm(content, request)
    >>> form.update()
    >>> configuration = config.registry.queryMultiAdapter((form.groups[0], request), IUIConfiguration)
    >>> configuration.to_ui_config()['fieldset']['switch_checked']
    True


Sub-forms and tab-forms
-----------------------

Inner sub-forms configurations are generators:

    >>> from pyams_form.interfaces.form import IInnerSubForm, IInnerTabForm
    >>> from pyams_form.subform import InnerEditForm

    >>> @implementer(IInnerSubForm)
    ... class InnerSubForm(InnerEditForm):
    ...     legend = 'Sub-form legend'
    ...     fields = Fields(IContent).select('description')

    >>> config.registry.registerAdapter(InnerSubForm, (IContent, IAdminLayer, EditForm),
    ...                                 IInnerSubForm, name='subform')

    >>> request = new_request()
    >>> form = EditForm(content, request)
    >>> form.update()
    >>> subform = form.subforms[0]
    >>> configuration = config.registry.queryMultiAdapter((subform, request), IUIConfiguration)
    >>> configuration
    <pyams_zmi.ui.form.SubFormUIConfiguration object at 0x...>
    >>> list(configuration.to_ui_config())[0]['fieldset']['legend']
    'Sub-form legend'

    >>> configuration = config.registry.queryMultiAdapter((form, request), IUIConfiguration)
    >>> form_content = configuration.get_form_configuration().props.config['content']
    >>> [item['fieldset']['legend'] for item in form_content]
    ['Properties', 'Sub-form legend']

    >>> config.registry.unregisterAdapter(InnerSubForm, (IContent, IAdminLayer, EditForm),
    ...                                   IInnerSubForm, name='subform')
    True

Sub-forms providing *IFormGroupSwitcher* are using the switcher configuration:

    >>> from pyams_zmi.interfaces.form import IFormGroupSwitcher
    >>> alsoProvides(subform, IFormGroupSwitcher)
    >>> config.registry.queryMultiAdapter((subform, request), IUIConfiguration)
    <pyams_zmi.ui.form.FormGroupSwitcherUIConfiguration object at 0x...>

Tab-forms are rendered as tabs:

    >>> @implementer(IInnerTabForm)
    ... class InnerTabForm(InnerEditForm):
    ...     title = 'Tab title'
    ...     fields = Fields(IContent).select('description')

    >>> config.registry.registerAdapter(InnerTabForm, (IContent, IAdminLayer, EditForm),
    ...                                 IInnerTabForm, name='tabform')

    >>> request = new_request()
    >>> form = EditForm(content, request)
    >>> form.update()
    >>> configuration = config.registry.queryMultiAdapter((form, request), IUIConfiguration)
    >>> form_content = configuration.get_form_configuration().props.config['content']
    >>> tabs = form_content[-1]
    >>> tabs['sub_form_type']
    'tabs'
    >>> tabs['tabs']['default_tab']
    'tab0_...'
    >>> tab = tabs['tabs']['items'][0]
    >>> tab['id']
    'tab0_...'
    >>> tab['fieldset']['legend']
    'Tab title'
    >>> [widget['name'] for widget in tab['fieldset']['content']]
    ['form.widgets.description']

    >>> config.registry.unregisterAdapter(InnerTabForm, (IContent, IAdminLayer, EditForm),
    ...                                   IInnerTabForm, name='tabform')
    True


Table group switchers
---------------------

Table group switchers are used to include a table into a form:

    >>> from pyams_zmi.interfaces.table import ITableGroupSwitcher
    >>> from myams_js.interfaces import IContentUIConfiguration

    >>> class Table:
    ...     context = content

    >>> @implementer(ITableGroupSwitcher)
    ... class TableSwitcher:
    ...     legend = 'Table switcher'
    ...     switcher_mode = 'always'
    ...     state = 'open'
    ...     table = Table()

    >>> switcher = TableSwitcher()
    >>> configuration = config.registry.queryMultiAdapter((switcher, request), IUIConfiguration)
    >>> configuration
    <pyams_zmi.ui.form.TableGroupSwitcherUIConfiguration object at 0x...>

An empty configuration is returned if the table doesn't have any UI configuration:

    >>> configuration.to_ui_config()
    {}

    >>> class TableUIConfiguration(UIComponentConfigurator):
    ...     def to_ui_config(self, **kwargs):
    ...         return {'component': 'ui.datatable'}
    >>> config.registry.registerAdapter(TableUIConfiguration, (Table, IAdminLayer),
    ...                                 IContentUIConfiguration)

    >>> result = configuration.to_ui_config()
    >>> fieldset = result['fieldset']
    >>> fieldset['legend'], fieldset['mode'], fieldset['collapsible'], fieldset['collapsed']
    ('Table switcher', 'always', True, False)
    >>> [item['component'] for item in fieldset['content']]
    ['ui.div', 'ui.datatable']

The first item is the table toolbar, which is provided by a content provider:

    >>> fieldset['content'][0]['props']['class_name']
    'myams-toolbar d-flex flex-row justify-content-end align-items-center'


AJAX form errors renderer
-------------------------

This renderer is used to convert form errors to JSON:

    >>> from pyams_zmi.ui.form import AJAXFormErrorsUIRenderer

    >>> class Widget:
    ...     name = 'form.widgets.name'
    >>> class WidgetError:
    ...     message = 'Required input is missing.'
    ...     widget = Widget()
    >>> class FormError:
    ...     message = 'Invalid form.'
    ...     widget = None
    >>> class Error:
    ...     message = 'Global error.'

    >>> status = {}
    >>> translate = request.localizer.translate
    >>> AJAXFormErrorsUIRenderer.get_widget_error(WidgetError(), status, translate)
    >>> AJAXFormErrorsUIRenderer.get_widget_error(FormError(), status, translate)
    >>> AJAXFormErrorsUIRenderer.get_widget_error(FormError(), status, translate)
    >>> AJAXFormErrorsUIRenderer.get_widget_error(Error(), status, translate)
    >>> AJAXFormErrorsUIRenderer.get_widget_error(Error(), status, translate)
    >>> pprint(status)
    {'@myams.errors': [{'field': 'form.widgets.name',
                        'message': 'Required input is missing.'},
                       {'message': 'Invalid form.'},
                       'Global error.']}


Tests cleanup:

    >>> tearDown()
