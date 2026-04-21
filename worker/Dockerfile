FROM python:3.11-slim

WORKDIR /worker

RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    npm \
    libpq-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Configurações Git para operação não interativa
ENV GIT_TERMINAL_PROMPT=0
ENV GIT_ASKPASS=echo
RUN git config --global credential.helper '!f() { echo "username=git"; echo "password=git"; }; f' \
    && git config --global --add url."https://github.com/".insteadOf "git@github.com:"

RUN pip install --no-cache-dir safety

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . /worker

# Criar usuário não-root
RUN addgroup --system appgroup && adduser --system --group appuser
RUN chown -R appuser:appgroup /worker
USER appuser

CMD ["rq", "worker", "--url", "redis://redis:6379/0", "default"]
