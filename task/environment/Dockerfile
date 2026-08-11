FROM public.ecr.aws/docker/library/python:3.13-slim-bookworm@sha256:01f42367a0a94ad4bc17111776fd66e3500c1d87c15bbd6055b7371d39c124fb

# Verifier dependencies are baked here so nothing is installed at verify time.
RUN pip install --no-cache-dir pytest==8.4.1 pytest-json-ctrf==0.3.5

# The registry ships as one tar so no checkout can rewrite a byte of the
# shelved bundles. The tar is copied in on its own and unpacked by the image's
# own tar, then removed; the calendar and the customs ride alongside as plain
# files. All three are the agent's own papers — the expected answer lives only
# under tests/, which never enters this image.
COPY data/registry.tar /app/registry.tar
RUN mkdir -p /app/registry \
    && tar -xf /app/registry.tar -C /app/registry \
    && rm -f /app/registry.tar
COPY data/calendar.csv data/binding-customs.md /app/registry/

WORKDIR /app
