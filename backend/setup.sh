#!/bin/bash
# This script sets up the backend server for the Rewear project.
set -euo pipefail
cd "$(dirname "$0")"

if [ ! -x venv/bin/python ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

echo "Installing dependencies..."
./venv/bin/python -m pip install -r requirements.txt

if [ ! -f .env ]; then
    echo "Creating .env from .env.example..."
    cp .env.example .env
fi

echo "Running database migrations..."
./venv/bin/python manage.py migrate

echo "Setup complete. You can now run the server with:"
echo "./backend/venv/bin/python backend/manage.py runserver"
