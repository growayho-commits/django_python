#!/usr/bin/env bash
cd ~/django_python && source venv/bin/activate && DJANGO_ALLOWED_HOSTS=* python manage.py runserver 127.0.0.1:8000
