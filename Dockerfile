FROM python:3.12-slim
WORKDIR /app
COPY --chmod=644 kampagne.py geschichten.py spuren.py erfolge.py plugin.py rueckblick.py app.py ./
COPY --chmod=755 static ./static
ENV PYTHONUNBUFFERED=1 ZUSTAND=/data/zustand.json
RUN useradd -m app && mkdir /data && chown app /data
USER app
VOLUME /data
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import urllib.request;urllib.request.urlopen('http://localhost:8000/healthz')"
CMD ["python", "app.py"]
