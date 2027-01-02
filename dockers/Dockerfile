# Standalone Dockerfile for learn_cv_preprocessing
# Note: Part 2 unified compose stack uses dockers/Dockerfile.app + docker-compose.yml.
FROM python:3.12-slim

ENV DEBIAN_FRONTEND=noninteractive \
    TZ=Asia/Seoul \
    LANG=ko_KR.UTF-8 \
    LANGUAGE=ko_KR:ko \
    LC_ALL=ko_KR.UTF-8 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MPLBACKEND=Agg

RUN apt-get update && apt-get install -y --no-install-recommends \
    git curl wget gcc g++ locales ca-certificates \
    procps libgl1 libglib2.0-0 libsm6 libxext6 libxrender1 \
    && ln -snf /usr/share/zoneinfo/$TZ /etc/localtime \
    && echo $TZ > /etc/timezone \
    && sed -i '/ko_KR.UTF-8/s/^# //g' /etc/locale.gen \
    && locale-gen ko_KR.UTF-8 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /workspace
COPY requirements.txt /workspace/requirements.txt
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir "torch>=2.16.0" --index-url https://download.pytorch.org/whl/cpu \
    && pip install --no-cache-dir -r /workspace/requirements.txt

COPY . /workspace
RUN python data/generate_samples.py

CMD ["bash"]
