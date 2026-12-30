import re
import secrets

import requests
from cachecontrol import CacheControl
from django.conf import settings
from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from google.auth import exceptions as google_exceptions
from google.auth.transport.requests import Request
from google.oauth2 import id_token
from rest_framework import exceptions, status
from rest_framework.authentication import BaseAuthentication, get_authorization_header

from .models import UserProfile

# Google's signing certificates are cacheable, so avoid fetching them per request.
_certs_request = Request(session=CacheControl(requests.Session()))


class AuthServiceUnavailable(exceptions.APIException):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    default_detail = 'Could not verify your sign-in right now. Please try again.'
    default_code = 'auth_unavailable'


class FirebaseAuthentication(BaseAuthentication):
    """Authenticate `Authorization: Bearer <Firebase ID token>` requests."""

    keyword = 'Bearer'

    def authenticate(self, request):
        header = get_authorization_header(request).split()
        if not header or header[0].lower() != self.keyword.lower().encode():
            return None
        if len(header) != 2:
            raise exceptions.AuthenticationFailed('Invalid authorization header.')

        try:
            claims = id_token.verify_firebase_token(
                header[1],
                _certs_request,
                audience=settings.FIREBASE_PROJECT_ID,
                clock_skew_in_seconds=10,
            )
        except google_exceptions.TransportError as error:
            raise AuthServiceUnavailable() from error
        except (ValueError, google_exceptions.GoogleAuthError) as error:
            raise exceptions.AuthenticationFailed('Invalid or expired sign-in token.') from error

        user = get_or_create_firebase_user(claims)
        if not user.is_active:
            raise exceptions.AuthenticationFailed('This account is disabled.')
        return user, claims

    def authenticate_header(self, request):
        return self.keyword


def get_or_create_firebase_user(claims):
    """Return the Django user for a verified token, creating it on first sign-in.

    Accounts are matched on the Firebase uid only. Emails are not used for
    matching because Firebase does not guarantee that they are verified.
    """
    uid = claims['sub']
    for _ in range(3):
        profile = UserProfile.objects.select_related('user').filter(firebase_uid=uid).first()
        if profile:
            return profile.user
        try:
            with transaction.atomic():
                user = User(username=_available_username(claims), email=claims.get('email') or '')
                user.set_unusable_password()
                user.save()
                UserProfile.objects.create(user=user, firebase_uid=uid)
                return user
        except IntegrityError:
            # A parallel request created the account or took the username.
            continue
    raise AuthServiceUnavailable()


def _available_username(claims):
    # Usernames are public, so never derive them from the email address.
    base = re.sub(r'[^\w.+-]+', '_', claims.get('name') or '').strip('_')[:140]
    if base and not User.objects.filter(username__iexact=base).exists():
        return base
    return f"{base or 'member'}_{secrets.token_hex(4)}"
