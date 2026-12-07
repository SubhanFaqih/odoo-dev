ARG ODOO_VERSION=20.0
FROM odoo:${ODOO_VERSION}

ARG HOST_UID=1000
ARG HOST_GID=1000

USER root

# Samakan UID/GID user odoo di container dengan user host
RUN existing_user=$(getent passwd "${HOST_UID}" | cut -d: -f1 || true) && \
    if [ -n "$existing_user" ] && [ "$existing_user" != "odoo" ]; then \
        userdel -r "$existing_user" 2>/dev/null || userdel "$existing_user"; \
    fi && \
    existing_group=$(getent group "${HOST_GID}" | cut -d: -f1 || true) && \
    if [ -n "$existing_group" ] && [ "$existing_group" != "odoo" ]; then \
        groupdel "$existing_group" 2>/dev/null || true; \
    fi && \
    groupmod -g "${HOST_GID}" odoo && \
    usermod -u "${HOST_UID}" -g "${HOST_GID}" odoo && \
    chown -R odoo:odoo /var/lib/odoo /mnt/extra-addons

# Install watchdog for --dev=reload on Python file changes
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3-watchdog \
    && rm -rf /var/lib/apt/lists/*

# Install dev/debugging tools and custom Python requirements
COPY requirements.txt /tmp/requirements.txt
RUN pip3 install --no-cache-dir --break-system-packages --ignore-installed \
    debugpy \
    ipython \
    -r /tmp/requirements.txt \
    && rm -f /tmp/requirements.txt

USER odoo
