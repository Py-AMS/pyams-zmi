# All Rights Reserved.
#
# This software is subject to the provisions of the Zope Public License,
# Version 2.1 (ZPL).  A copy of the ZPL should accompany this distribution.
# THIS SOFTWARE IS PROVIDED "AS IS" AND ANY AND ALL EXPRESS OR IMPLIED
# WARRANTIES ARE DISCLAIMED, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
# WARRANTIES OF TITLE, MERCHANTABILITY, AGAINST INFRINGEMENT, AND FITNESS
# FOR A PARTICULAR PURPOSE.
#

from myams_js.interfaces import IContentUIConfiguration, IUIConfiguration
from myams_js.ui import UIComponentConfigurator
from pyams_skin.interfaces.viewlet import IAlertMessage
from pyams_utils.adapter import adapter_config
from pyams_zmi.interfaces import IAdminLayer

__docformat__ = 'restructuredtext'


@adapter_config(required=(IAlertMessage, IAdminLayer),
                provides=IUIConfiguration)
@adapter_config(required=(IAlertMessage, IAdminLayer),
                provides=IContentUIConfiguration)
class AlertMessageUIConfiguration(UIComponentConfigurator):
    """Alert message UI configuration"""

    def to_ui_config(self, **kwargs):
        """Get UI configuration"""
        return {
            'component': 'ui.html',
            'props': {
                'html': self.context.render()
            }
        }
