==========================
PyAMS_zmi.ui.button module
==========================

This module provides UI configurations for form buttons and actions.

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

    >>> from zope.i18n.locales import locales
    >>> from zope.interface import Interface, alsoProvides, implementer
    >>> from myams_js.interfaces import IActionUIConfiguration, IUIConfiguration
    >>> from pyams_form.button import Buttons
    >>> from pyams_form.form import EditForm
    >>> from pyams_skin.schema.button import ActionButton, CloseButton, ResetButton, \
    ...     SubmitButton
    >>> from pyams_zmi.interfaces import IAdminLayer

    >>> class IContent(Interface):
    ...     """Content marker interface"""

    >>> @implementer(IContent)
    ... class Content:
    ...     __name__ = ''
    ...     __parent__ = None

    >>> content = Content()
    >>> request = DummyRequest(context=content)
    >>> request.locale = locales.getLocale('en')
    >>> alsoProvides(request, IAdminLayer)

    >>> class IFormButtons(Interface):
    ...     submit = SubmitButton(name='submit', title='Submit')
    ...     danger = SubmitButton(name='danger', title='Delete')
    ...     action = ActionButton(name='action', title='Action')
    ...     reset = ResetButton(name='reset', title='Reset')
    ...     close = CloseButton(name='close', title='Close')

    >>> class TestForm(EditForm):
    ...     buttons = Buttons(IFormButtons)

    >>> form = TestForm(content, request)
    >>> form.update()
    >>> list(form.actions.keys())
    ['submit', 'danger', 'action', 'reset', 'close']

    >>> def get_config(name):
    ...     action = form.actions[name]
    ...     configuration = config.registry.queryMultiAdapter((action, action.field, request),
    ...                                                       IUIConfiguration)
    ...     return configuration.to_ui_config()


Submit buttons
--------------

    >>> pprint(get_config('submit'))
    {'class_name': 'submit-widget submitbutton-field',
     'label': 'Submit',
     'name': 'form.buttons.submit',
     'type': 'submit',
     'value': 'Submit',
     'variant': 'primary'}

Bootstrap variant and CSS class are extracted from action CSS class:

    >>> form.actions['danger'].klass
    'submit-widget submitbutton-field'
    >>> form.actions['danger'].klass = 'btn btn-danger my-class'
    >>> pprint(get_config('danger'))
    {'class_name': 'btn my-class',
     'label': 'Delete',
     'name': 'form.buttons.danger',
     'type': 'submit',
     'value': 'Delete',
     'variant': 'danger'}

Unknown variants are ignored, and the default variant is used:

    >>> form.actions['danger'].klass = 'btn-unknown btn-outline'
    >>> result = get_config('danger')
    >>> result['variant'], result['class_name']
    ('primary', '')


Action buttons
--------------

Action buttons are redirecting to their target, or opening it in a modal:

    >>> pprint(get_config('action'))
    {'action': {'target': None, 'type': 'redirect'},
     'class_name': 'submit-widget actionbutton-field',
     'label': 'Action',
     'name': 'form.buttons.action',
     'type': 'action',
     'value': 'Action',
     'variant': 'info'}

    >>> action = form.actions['action']
    >>> action.href = 'http://example.com/target.html'
    >>> get_config('action')['action']
    {'type': 'redirect', 'target': 'http://example.com/target.html'}
    >>> action.modal_target = True
    >>> get_config('action')['action']
    {'type': 'modal', 'target': 'http://example.com/target.html'}


Reset and close buttons
-----------------------

    >>> pprint(get_config('reset'))
    {'class_name': 'submit-widget resetbutton-field',
     'label': 'Reset',
     'name': 'form.buttons.reset',
     'type': 'reset',
     'value': 'Reset',
     'variant': 'light'}
    >>> pprint(get_config('close'))
    {'class_name': 'submit-widget closebutton-field',
     'label': 'Close',
     'name': 'form.buttons.close',
     'type': 'cancel',
     'value': 'Close',
     'variant': 'light'}


Custom action configuration
---------------------------

A custom configuration can be registered for a given form action:

    >>> class CustomActionUIConfiguration:
    ...     def __init__(self, context, request, view):
    ...         pass
    ...     def get_button_config(self, action):
    ...         return {'type': 'custom', 'name': action.name}

    >>> config.registry.registerAdapter(CustomActionUIConfiguration,
    ...                                 (IContent, IAdminLayer, TestForm),
    ...                                 IActionUIConfiguration, name='submit')
    >>> config.registry.registerAdapter(CustomActionUIConfiguration,
    ...                                 (IContent, IAdminLayer, TestForm),
    ...                                 IActionUIConfiguration, name='action')
    >>> get_config('submit')
    {'type': 'custom', 'name': 'form.buttons.submit'}
    >>> get_config('action')
    {'type': 'custom', 'name': 'form.buttons.action'}
    >>> get_config('reset')['type']
    'reset'

    >>> config.registry.unregisterAdapter(CustomActionUIConfiguration,
    ...                                   (IContent, IAdminLayer, TestForm),
    ...                                   IActionUIConfiguration, name='submit')
    True
    >>> config.registry.unregisterAdapter(CustomActionUIConfiguration,
    ...                                   (IContent, IAdminLayer, TestForm),
    ...                                   IActionUIConfiguration, name='action')
    True


Form actions
------------

The *FormActionUIConfiguration* class can be used to get the configuration of a form action
from its name:

    >>> from pyams_zmi.ui.button import FormActionUIConfiguration
    >>> configuration = FormActionUIConfiguration(content, request, form, 'action')
    >>> pprint(configuration.to_ui_config())
    {'class_name': 'submit-widget actionbutton-field',
     'label': 'Action',
     'name': 'form.buttons.action',
     'type': 'action',
     'value': 'Action',
     'variant': 'info'}


Tests cleanup:

    >>> tearDown()
