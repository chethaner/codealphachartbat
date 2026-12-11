FROM python:3.12-slim

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY app.py faq_matching.py faqs.json ./
COPY web/ web/

USER 65534:65534
EXPOSE 3000
CMD ["python", "app.py", "--host", "0.0.0.0"]
