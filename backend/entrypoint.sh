#!/bin/sh
# Apply migrations and add demo data (only on an empty DB), then start the server.
set -e
python manage.py migrate --noinput
if [ "${SEED_DEMO:-1}" = "1" ]; then
  python manage.py seed_demo
fi
exec "$@"
