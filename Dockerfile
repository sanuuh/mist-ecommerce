# ---- Base image ----
FROM python:3.10-slim

# ---- Set working directory ----
WORKDIR /app

# ---- Copy project files ----
COPY . /app

# ---- Install dependencies ----
RUN pip install --upgrade pip
RUN pip install django pillow gunicorn

# ---- Expose port ----
EXPOSE 8000

# ---- Run migrations & start server ----
CMD ["bash", "-c", "python manage.py migrate && gunicorn Mist.wsgi:application --bind 0.0.0.0:8000"]
