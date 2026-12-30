"""Create the admin account described by the DJANGO_SUPERUSER_* variables."""
import os
import sys

import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rewear_project.settings')
django.setup()

from django.contrib.auth import get_user_model  # noqa: E402

User = get_user_model()

username = os.getenv('DJANGO_SUPERUSER_USERNAME', 'admin')
email = os.getenv('DJANGO_SUPERUSER_EMAIL', '')
password = os.getenv('DJANGO_SUPERUSER_PASSWORD')

if User.objects.filter(username=username).exists():
    print(f"Superuser '{username}' already exists.")
elif not password:
    sys.exit('Set DJANGO_SUPERUSER_PASSWORD (in .env or the environment) first.')
else:
    User.objects.create_superuser(username, email, password)
    print(f"Superuser '{username}' created.")
