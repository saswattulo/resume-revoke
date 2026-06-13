# Resume Revoke — Streamlit + Tectonic in one image.
FROM python:3.12-slim

# Tectonic runtime deps (it fetches LaTeX packages on demand at first run).
RUN apt-get update && apt-get install -y --no-install-recommends \
        curl ca-certificates libfontconfig1 libgraphite2-3 libharfbuzz0b \
        libicu72 libssl3 \
    && rm -rf /var/lib/apt/lists/*

# Install the Tectonic binary.
RUN curl --proto '=https' --tlsv1.2 -fsSL https://drop-sh.fullyjustified.net | sh \
    && mv tectonic /usr/local/bin/tectonic

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

# API keys are supplied at runtime, e.g.:
#   docker run -p 8501:8501 --env-file .env resume-revoke
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501"]
