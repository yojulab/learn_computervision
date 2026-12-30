FROM python:3.12-slim

ENV DEBIAN_FRONTEND=noninteractive \
    TZ=Asia/Seoul \
    LANG=ko_KR.UTF-8 \
    LANGUAGE=ko_KR:ko \
    LC_ALL=ko_KR.UTF-8 \
    PYTHONPATH=/apps/learn_computervision

RUN apt-get update && apt-get install -y --no-install-recommends \
    git curl gcc g++ libglib2.0-0 locales \
    && sed -i '/ko_KR.UTF-8/s/^# //g' /etc/locale.gen \
    && locale-gen ko_KR.UTF-8 \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir uv

WORKDIR /apps/learn_computervision
COPY . /apps/learn_computervision

RUN uv pip install --system --no-cache -e .

CMD ["tail", "-f", "/dev/null"]
