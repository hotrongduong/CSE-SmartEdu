#!/bin/sh

set -e

echo "Waiting for PostgreSQL..."
while ! nc -z db 5432; do
  sleep 0.1
done
echo "PostgreSQL started"

# --- BỎ COMMENT ĐOẠN NÀY ---
echo "Making migrations..."
python manage.py makemigrations

echo "Applying migrations..."
python manage.py migrate
# ---------------------------

# echo "Collecting static..."  <-- Cái này tạm thời cứ để đóng, dùng sau

echo "Starting Django Server..."
python manage.py runserver 0.0.0.0:8000