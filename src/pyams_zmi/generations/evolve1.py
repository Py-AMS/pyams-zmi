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

"""PyAMS_*** module

"""

import logging

from zope.intid.interfaces import IIntIds
from zope.location import locate
from zope.principalannotation.interfaces import IPrincipalAnnotationUtility

from pyams_utils.registry import get_local_registry, set_local_registry
from pyams_zmi.interfaces.profile import IUserProfile, USER_PROFILE_KEY

__docformat__ = 'restructuredtext'


LOGGER = logging.getLogger('PyAMS (ZMI)')


def evolve(site):
    """Evolve 1: update roles annotations"""
    registry = get_local_registry()
    try:
        set_local_registry(site.getSiteManager())
        intids = registry.queryUtility(IIntIds)
        principals = registry.queryUtility(IPrincipalAnnotationUtility)
        if (intids is not None) and (principals is not None):
            for annotations in principals.annotations.values():
                profile = annotations.get(USER_PROFILE_KEY)
                if profile is not None:
                    locate(profile, profile.__parent__, f'++zmi-profile++{intids.register(profile)}')
    finally:
        set_local_registry(registry)
