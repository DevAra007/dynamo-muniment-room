FROM public.ecr.aws/docker/library/python:3.13-slim-bookworm@sha256:01f42367a0a94ad4bc17111776fd66e3500c1d87c15bbd6055b7371d39c124fb

# Verifier dependencies are baked here so nothing is installed at verify time.
RUN pip install --no-cache-dir pytest==8.4.1 pytest-json-ctrf==0.3.5

# The registry ships as one tar so no checkout or copy can rewrite a byte of
# the shelved bundles; the calendar and the customs ride alongside as plain
# files.  Everything lands under /app/registry and the seed is removed.
COPY data /tmp/seed
RUN mkdir -p /app/registry \
    && tar -xf /tmp/seed/registry.tar -C /app/registry \
    && cp /tmp/seed/calendar.csv /tmp/seed/binding-customs.md /app/registry/ \
    && rm -rf /tmp/seed

WORKDIR /app
