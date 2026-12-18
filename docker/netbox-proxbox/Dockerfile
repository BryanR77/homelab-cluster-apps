# NetBox image with plugins pip-installed into the official image's venv:
#   netbox-proxbox    https://github.com/emersonfelipesp/netbox-proxbox
#   netbox-qrcode     https://github.com/netbox-community/netbox-qrcode
#   netbox-branching  https://github.com/netboxlabs/netbox-branching
# Which plugins are enabled is decided by `plugins` in the netbox values file.
#
# NETBOX_VERSION has no default on purpose: the build workflow
# (.github/workflows/netbox-proxbox-image.yml) passes the appVersion of the netbox
# chart pinned in apps/netbox.yaml and tags the image with it, and the chart's
# default image tag is that same appVersion. So the NetBox version tracks the chart
# and is never pinned here. For a local build, pass --build-arg NETBOX_VERSION=vX.Y.Z.
ARG NETBOX_VERSION
FROM ghcr.io/netbox-community/netbox:${NETBOX_VERSION}

# The base image's venv is created with `uv venv` (no --seed), so it has no pip
# binary at all. Use uv itself (same tool the base image is built with) to
# install into that venv instead.
COPY --from=ghcr.io/astral-sh/uv:0.11 /uv /usr/local/bin/uv
RUN uv pip install --python /opt/netbox/venv/bin/python --no-cache \
    netbox-proxbox \
    netbox-qrcode \
    netboxlabs-netbox-branching

# netbox-branching needs DATABASES wrapped in DynamicSchemaDict plus its DB router,
# which the chart's YAML-built configuration.py cannot express; see the file.
COPY local_settings.py /opt/netbox/netbox/netbox/local_settings.py

# The base image runs collectstatic at build time, before the plugins exist,
# so their JS/CSS never reached /opt/netbox/netbox/static and NetBox served
# 404s for them (proxbox's endpoint status badges spun forever and its
# connection-approval panel never loaded). Collect again with the plugins
# enabled, as netbox-docker documents for plugins with static files. The
# temporary plugins.py is restored afterwards; at runtime the chart's own
# config provides PLUGINS.
# Loading every plugin here also makes the build a compatibility gate: NetBox
# refuses a plugin whose min/max_version excludes this release, and branching
# checks its DATABASES/router setup on startup. So a chart bump to a NetBox a
# plugin does not support fails this build (on the Renovate PR) and never
# reaches the cluster. netbox_branching must be the last plugin.
RUN cp /etc/netbox/config/plugins.py /tmp/plugins.py.orig \
 && printf 'PLUGINS = ["netbox_proxbox", "netbox_qrcode", "netbox_branching"]\n' > /etc/netbox/config/plugins.py \
 && DEBUG=true SECRET_KEY="build-time-only-collectstatic-dummy-key-000000000000" \
    /opt/netbox/venv/bin/python /opt/netbox/netbox/manage.py collectstatic --no-input \
 && mv /tmp/plugins.py.orig /etc/netbox/config/plugins.py \
 && test -f /opt/netbox/netbox/static/netbox_proxbox/js/connection-authority.js
