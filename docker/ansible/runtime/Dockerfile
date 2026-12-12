# Build from the repo root.
# Targets:
#   runtime  -- ansible-core plus the Galaxy dependencies from requirements.yml,
#               for applying playbooks over ssh with the project mounted at /work
#   molecule -- runtime + molecule, for testing roles against the host's
#               Docker daemon (mount /var/run/docker.sock and add its group)

# ---------------------------------------------------------------------------
# builder: resolve ansible-core and the Galaxy dependencies into a
# self-contained virtualenv
# ---------------------------------------------------------------------------
FROM python:3.13-alpine3.24@sha256:1e1f6334529d1fb26a2ef619d7cffb30a7c7d7cc1cc7338ebee283a58d1aeaca AS builder

ENV PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_ROOT_USER_ACTION=ignore \
    # ansible-galaxy runs in the builder too; keep its bytecode out of the venv.
    PYTHONDONTWRITEBYTECODE=1 \
    # Fail loudly if a dependency has no wheel for the target platform
    # instead of silently pulling in a compiler at build time.
    PIP_ONLY_BINARY=:all:

COPY docker/ansible/runtime/requirements.txt /tmp/requirements.txt

# The venv is created without pip and populated by the image's own pip via
# --python, so no installer ever lands in a shipped image. --no-compile
# keeps bytecode caches out of it too (as a flag: pip ignores the env form
# when re-executing under --python).
RUN python -m venv --without-pip /opt/venv \
    && pip --python /opt/venv/bin/python install --no-compile -r /tmp/requirements.txt

# Galaxy roles and collections.
COPY ansible/requirements.yml /tmp/requirements.yml
# git: roles are pinned to commits and fetched from their repositories
RUN apk add --no-cache git \
    && /opt/venv/bin/ansible-galaxy role install -r /tmp/requirements.yml -p /opt/venv/share/ansible/roles \
    && /opt/venv/bin/ansible-galaxy collection install -r /tmp/requirements.yml -p /opt/venv/share/ansible/collections

# ---------------------------------------------------------------------------
# builder-molecule: the same virtualenv plus the molecule layer
# ---------------------------------------------------------------------------
FROM builder AS builder-molecule

COPY docker/ansible/runtime/requirements-molecule.txt /tmp/requirements-molecule.txt

RUN pip --python /opt/venv/bin/python install --no-compile -r /tmp/requirements-molecule.txt

# ---------------------------------------------------------------------------
# base: everything the shipped images share except the virtualenv
# ---------------------------------------------------------------------------
FROM python:3.13-alpine3.24@sha256:1e1f6334529d1fb26a2ef619d7cffb30a7c7d7cc1cc7338ebee283a58d1aeaca AS base

RUN apk add --no-cache \
    # the transport behind the default ssh connection plugin
    openssh-client \
    # password-based ssh and become auth (--ask-pass/--ask-become-pass)
    sshpass \
    # scm-sourced ansible-galaxy requirements
    git \
    && adduser -D -u 1000 -h /home/operator operator

ENV PATH="/opt/venv/bin:${PATH}" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HOME=/home/operator \
    ANSIBLE_HOME=/home/operator/.ansible \
    FORCE_COLOR=1

LABEL org.opencontainers.image.licenses="GPL-3.0-only"

USER operator
WORKDIR /work

CMD ["sh"]

# ---------------------------------------------------------------------------
# runtime: base + ansible-core + Galaxy dependencies
# ---------------------------------------------------------------------------
FROM base AS runtime

# SOPS, which decrypts the *.sops.yaml files in the inventory (the
# community.sops vars plugin calls it). Release v3.13.3.
ARG TARGETARCH
USER root
RUN case "${TARGETARCH}" in \
        amd64) checksum=e5bec3346a873ae91d871550f3e698c1aad962aff462a080e40f25fde17fef6b ;; \
        arm64) checksum=53b0abacd38ef1b12a66d6c100956691b9cefce018d91f81e73ddf7438b94d77 ;; \
        *) echo "no SOPS checksum for ${TARGETARCH}" >&2; exit 1 ;; \
    esac \
    && wget -q -O /usr/local/bin/sops \
        "https://github.com/getsops/sops/releases/download/v3.13.3/sops-v3.13.3.linux.${TARGETARCH}" \
    && echo "${checksum}  /usr/local/bin/sops" | sha256sum -c - \
    && chmod 0755 /usr/local/bin/sops
USER operator

COPY --from=builder --chown=root:root /opt/venv /opt/venv

LABEL org.opencontainers.image.title="ansible-runtime" \
      org.opencontainers.image.description="Execution environment for Ansible: ansible-core over ssh"

# ---------------------------------------------------------------------------
# molecule: base + ansible-core + Galaxy dependencies + molecule
# ---------------------------------------------------------------------------
FROM base AS molecule

USER root
RUN apk add --no-cache docker-cli
USER operator

COPY --from=builder-molecule --chown=root:root /opt/venv /opt/venv

# Molecule runs with its own generated ansible.cfg, so the baked-in paths have
# to come from the environment here.
ENV ANSIBLE_COLLECTIONS_PATH=/opt/venv/share/ansible/collections:/home/operator/.ansible/collections \
    ANSIBLE_ROLES_PATH=/opt/venv/share/ansible/roles:/home/operator/.ansible/roles

LABEL org.opencontainers.image.title="ansible-molecule" \
      org.opencontainers.image.description="Role testing for Ansible: molecule with the docker driver"
