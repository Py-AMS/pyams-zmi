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

"""PyAMS_zmi.resources module

This module defines a custom adapter which is used to get access to custom CSS and Javascript
resources which can be defined in PyAMS ZMI configuration.

This modules also defines the MyAMS bundle which is used for management interface.
"""

from zope.interface import Interface

from myams_js import myams
from pyams_layer.interfaces import IResources
from pyams_utils.adapter import ContextRequestViewAdapter, adapter_config
from pyams_zmi.interfaces import IAdminLayer

__docformat__ = 'restructuredtext'


@adapter_config(required=(Interface, IAdminLayer, Interface),
                provides=IResources)
class ZMIResourcesAdapter(ContextRequestViewAdapter):
    """ZMI resources adapter"""

    weight = 10

    @property
    def resources(self):
        """Resources getter"""
        yield myams
