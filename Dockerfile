# QuantPlan — reproducible research environment
FROM python:3.11-slim

LABEL org.opencontainers.image.title="QuantPlan"
LABEL org.opencontainers.image.description="Migration Decision Stability under Joint Temporal and Operational Uncertainty"
LABEL org.opencontainers.image.version="0.1.0"
LABEL org.opencontainers.image.licenses="MIT"
LABEL org.opencontainers.image.source="https://github.com/gitdeeper16/QuantPlan"

WORKDIR /opt/quantplan

RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . ./
RUN pip install --no-cache-dir -e .

CMD ["pytest", "tests/", "-v"]
