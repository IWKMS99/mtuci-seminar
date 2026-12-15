FROM python:3.14.11-slim
WORKDIR /opt/seminar
COPY src src
COPY tests tests
ENV HOST=0.0.0.0 PORT=8080 PYTHONDONTWRITEBYTECODE=1
USER 65534:65534
CMD ["python","src/server.py"]
