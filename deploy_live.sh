#!/usr/bin/env bash
set -e
ssh -o StrictHostKeyChecking=no -i ~/.ssh/live_server.key ubuntu@130.210.44.72 \
  "cd /home/ubuntu/django_python && git pull origin main && ./venv/bin/python manage.py migrate --settings=settings.production && ./venv/bin/python manage.py collectstatic --noinput --settings=settings.production && sudo systemctl restart hybrid_marketplace && sleep 2 && curl -fsS -o /dev/null -w 'LIVE_HTTP_%{http_code}\n' https://brovex.in/ && echo LIVE_DEPLOY_OK"
