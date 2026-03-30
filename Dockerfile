FROM python:3.10-slim

RUN apt-get update && apt-get install -y \
    libnss3 \
    libgbm-dev \
    libasound2 \
    libxrender1 \
    libxtst6 \
    xvfb \
    libatk-bridge2.0-0 \
    libcups2 \
    libxcomposite1 \
    libxdamage1 \
    libxfixes3 \
    libxrandr2 \
    libxkbcommon0 \
    libpango-1.0-0 \
    libcairo2 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN yes | plotly_get_chrome

COPY . .

ENV PORT=8080

CMD ["gunicorn", "--bind", ":8080", "--workers", "1", "--threads", "8", "--timeout", "0", "app:server"]