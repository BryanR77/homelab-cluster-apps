"""Database settings required by the netbox-branching plugin.

NetBox imports netbox/netbox/local_settings.py at the very end of settings.py. The
netbox Helm chart mounts its own configuration.py (built from YAML), which cannot
hold Python objects. So this file wraps the DATABASES that settings.py has already
built from that config in DynamicSchemaDict, and adds the branch-aware router, as
the plugin's install guide requires.

It only applies when netbox_branching is in PLUGINS, so the image still runs
unchanged with the plugin disabled.
"""

from .settings import DATABASES as _DATABASES, PLUGINS as _PLUGINS

if "netbox_branching" in _PLUGINS:
    from netbox_branching.utilities import DynamicSchemaDict

    DATABASES = DynamicSchemaDict(_DATABASES)
    DATABASE_ROUTERS = ["netbox_branching.database.BranchAwareRouter"]
