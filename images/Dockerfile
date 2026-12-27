FROM python:3.12-bookworm AS base
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      iproute2 iptables openssh-server openssh-client \
 && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir setuptools wheel
# "build" has no password and no sudo. '*' allows key login.
RUN useradd -m -s /bin/bash build && usermod -p '*' build
RUN mkdir -p /run/sshd /var/log/mirror /srv/mirror

FROM base AS runner

FROM base AS server
COPY server.py /opt/mirror/server.py
