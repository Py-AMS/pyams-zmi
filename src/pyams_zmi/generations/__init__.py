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

"""PyAMS_zmi.generations base module

"""

import sys
from importlib import import_module

from pyams_site.interfaces import ISiteGenerations
from pyams_utils.registry import utility_config

__docformat__ = 'restructuredtext'


@utility_config(name='PyAMS ZMI', provides=ISiteGenerations)
class ZMIGenerationsChecker:
    """ZMI generations checker"""

    order = 75
    generation = 2

    def evolve(self, site, current=None):  # pylint: disable=no-self-use,unused-argument
        """Check for required utilities"""
        if not current:
            current = 1
        for generation in range(current, self.generation):
            module_name = 'pyams_zmi.generations.evolve{}'.format(generation)
            module = sys.modules.get(module_name)
            if module is None:
                module = import_module(module_name)
            module.evolve(site)
