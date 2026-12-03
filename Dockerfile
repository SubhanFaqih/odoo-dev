ARG ODOO_VERSION=20.0
FROM odoo:${ODOO_VERSION}

USER root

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
