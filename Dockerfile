FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py tts.py catalog.py samples.py voice_studio.py voice_contract.py README.md learning_guide.md ./
COPY static/ ./static/
COPY docs/ ./docs/
COPY sample_assets/ ./sample_assets/
COPY voice_assets/ ./voice_assets/
RUN useradd --uid 10001 --create-home appuser
USER 10001
CMD ["python", "app.py"]
