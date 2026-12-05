#!/usr/bin/env bash
cd ~/django_python && source venv/bin/activate
pkill -f "manage.py runserver" 2>/dev/null || true
sleep 1
nohup env DJANGO_ALLOWED_HOSTS=* python manage.py runserver 127.0.0.1:8585 >/tmp/preview.log 2>&1 &
sleep 3
echo ">>> Open Dev Preview: https://dev.brovex.in/ (Port 8585) <<<"
