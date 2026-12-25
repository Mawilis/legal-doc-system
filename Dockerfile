FROM python:3.12-slim AS dependency-builder

ENV PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /build

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       build-essential git libjpeg62-turbo-dev zlib1g-dev libtiff-dev \
       libfreetype6-dev liblcms2-dev libwebp-dev libopenjp2-7-dev \
       libharfbuzz-dev libfribidi-dev libxcb1-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./requirements.txt
RUN python -m pip install --no-cache-dir --upgrade pip \
    && python -m pip wheel --no-cache-dir --wheel-dir=/wheels -r requirements.txt

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       ca-certificates curl libjpeg62-turbo zlib1g libtiff6 libfreetype6 \
       liblcms2-2 libwebp7 libopenjp2-7 libharfbuzz0b libfribidi0 libxcb1 \
    && rm -rf /var/lib/apt/lists/*

COPY --from=dependency-builder /wheels /wheels
RUN python -m pip install --no-cache-dir --no-index --find-links=/wheels /wheels/*.whl \
    && python - <<'PY'
from PIL import Image, ImageMath
assert Image.__version__ == "13.1.0.dev0"
minimum = Image.new("I", (1, 1), -(2**31))
minus_one = Image.new("I", (1, 1), -1)
assert ImageMath.lambda_eval(lambda args: args["a"] / args["b"], a=minimum, b=minus_one).getpixel((0, 0)) == -(2**31)
assert ImageMath.lambda_eval(lambda args: args["a"] % args["b"], a=minimum, b=minus_one).getpixel((0, 0)) == 0
PY
    && rm -rf /wheels

COPY requirements.txt ./requirements.txt
COPY tools ./tools

RUN groupadd --system eos \
    && useradd --system --gid eos --home-dir /app eos \
    && mkdir -p /app/data /app/reports /var/log/wilsy-os \
    && chown -R eos:eos /app /var/log/wilsy-os

USER eos
EXPOSE 9095

HEALTHCHECK --interval=30s --timeout=5s --start-period=45s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:9095/', timeout=3).read()" || exit 1

CMD ["python", "-m", "uvicorn", "tools.eos.api.server:app", "--host", "0.0.0.0", "--port", "9095"]
