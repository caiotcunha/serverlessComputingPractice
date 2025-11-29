FROM python:3.9-slim-bullseye

WORKDIR /app

COPY ./requirements.txt .
RUN pip install --requirement requirements.txt

COPY ./dashboard.py .

CMD ["streamlit", "run", "dashboard.py", "--server.port", "50033", "--server.address", "0.0.0.0"]
