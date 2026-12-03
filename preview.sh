#!/usr/bin/env bash
cd ~/django_python && source venv/bin/activate
pkill -f "manage.py runserver" 2>/dev/null || true
sleep 1
echo ">>> Open Dev Preview: https://130.210.76.164.nip.io/ (Port 8585) <<<"
DJANGO_ALLOWED_HOSTS=* python manage.py runserver 127.0.0.1:8585
