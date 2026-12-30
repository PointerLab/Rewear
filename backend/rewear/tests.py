import datetime
import io
import json
import shutil
import tempfile
import time
from types import SimpleNamespace
from unittest.mock import patch

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from google.auth import crypt, exceptions, jwt
from PIL import Image
from rest_framework.test import APITestCase

from .models import ClothingItem, UserProfile

PROJECT_ID = 'test-project'
KEY_ID = 'test-key'
MEDIA_ROOT = tempfile.mkdtemp(prefix='rewear-tests-')


def make_signer():
    """Return a token signer and the matching certificate."""
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    name = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, 'test')])
    now = datetime.datetime.now(datetime.timezone.utc)
    cert = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - datetime.timedelta(days=1))
        .not_valid_after(now + datetime.timedelta(days=1))
        .sign(key, hashes.SHA256())
    )
    pem = key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.TraditionalOpenSSL,
        serialization.NoEncryption(),
    )
    return crypt.RSASigner.from_string(pem, KEY_ID), cert.public_bytes(serialization.Encoding.PEM).decode()


SIGNER, CERTIFICATE = make_signer()
OTHER_SIGNER, _ = make_signer()


def fake_certs_request(url, method='GET', **kwargs):
    return SimpleNamespace(status=200, data=json.dumps({KEY_ID: CERTIFICATE}).encode(), headers={})


def make_token(uid, signer=SIGNER, **overrides):
    now = int(time.time())
    claims = {
        'iss': f'https://securetoken.google.com/{PROJECT_ID}',
        'aud': PROJECT_ID,
        'sub': uid,
        'iat': now - 60,
        'exp': now + 3600,
        'email': f'{uid}@example.com',
        'name': uid.title(),
        **overrides,
    }
    return jwt.encode(signer, claims).decode()


def make_image(name='photo.png'):
    buffer = io.BytesIO()
    Image.new('RGB', (4, 4), 'green').save(buffer, 'PNG')
    return SimpleUploadedFile(name, buffer.getvalue(), content_type='image/png')


@override_settings(FIREBASE_PROJECT_ID=PROJECT_ID, MEDIA_ROOT=MEDIA_ROOT)
class ApiTestCase(APITestCase):
    item_data = {
        'name': 'Denim jacket',
        'description': 'Barely worn',
        'category': 'top',
        'type': 'men',
        'size': 'M',
        'condition': 'used',
    }

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_ROOT, ignore_errors=True)

    def setUp(self):
        patcher = patch('rewear.authentication._certs_request', fake_certs_request)
        patcher.start()
        self.addCleanup(patcher.stop)

    def sign_in(self, uid, **token_options):
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {make_token(uid, **token_options)}')

    def sign_out(self):
        self.client.credentials()

    def create_item(self, uid, **overrides):
        self.sign_in(uid)
        response = self.client.post('/api/items/', {**self.item_data, **overrides})
        self.assertEqual(response.status_code, 201, response.data)
        return response.data


class AuthenticationTests(ApiTestCase):
    def test_first_sign_in_creates_one_account(self):
        self.sign_in('alice')
        first = self.client.get('/api/profiles/me/')
        second = self.client.get('/api/profiles/me/')

        self.assertEqual(first.status_code, 200)
        self.assertEqual(first.data['id'], second.data['id'])
        self.assertEqual(first.data['user']['username'], 'Alice')
        self.assertEqual(first.data['user']['email'], 'alice@example.com')
        self.assertEqual(User.objects.count(), 1)

    def test_people_with_the_same_name_get_separate_accounts(self):
        self.sign_in('uid-1', name='Sam')
        first = self.client.get('/api/profiles/me/').data
        self.sign_in('uid-2', name='Sam')
        second = self.client.get('/api/profiles/me/').data

        self.assertNotEqual(first['id'], second['id'])
        self.assertNotEqual(first['user']['username'], second['user']['username'])

    def test_matching_email_does_not_take_over_an_existing_account(self):
        admin = User.objects.create_superuser('admin', 'admin@example.com', 'secret')
        self.sign_in('mallory', email='admin@example.com', name='admin')

        response = self.client.get('/api/profiles/me/')

        self.assertNotEqual(response.data['user']['id'], admin.id)

    def test_username_does_not_reveal_the_email(self):
        self.sign_in('uid-1', name=None, email='private.person@example.com')
        self.assertNotIn('private', self.client.get('/api/profiles/me/').data['user']['username'])

    def test_untrusted_tokens_are_rejected(self):
        now = int(time.time())
        bad_tokens = {
            'wrong signature': make_token('alice', signer=OTHER_SIGNER),
            'another project': make_token(
                'alice', aud='other', iss='https://securetoken.google.com/other'
            ),
            'wrong issuer': make_token('alice', iss='https://example.com'),
            'expired': make_token('alice', iat=now - 7200, exp=now - 3600),
            'garbage': 'not-a-token',
        }
        for reason, token in bad_tokens.items():
            with self.subTest(reason):
                self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
                self.assertEqual(self.client.get('/api/profiles/me/').status_code, 401)
        self.assertEqual(User.objects.count(), 0)

    def test_disabled_account_is_rejected(self):
        self.sign_in('alice')
        self.client.get('/api/profiles/me/')
        User.objects.update(is_active=False)
        self.assertEqual(self.client.get('/api/profiles/me/').status_code, 401)

    def test_certificate_outage_is_not_reported_as_a_bad_token(self):
        self.sign_in('alice')
        with patch('rewear.authentication._certs_request', side_effect=exceptions.TransportError('down')):
            self.assertEqual(self.client.get('/api/profiles/me/').status_code, 503)


class ClothingItemTests(ApiTestCase):
    def test_anyone_can_browse_but_not_create(self):
        self.create_item('alice')
        self.sign_out()

        self.assertEqual(len(self.client.get('/api/items/').data), 1)
        self.assertEqual(self.client.post('/api/items/', self.item_data).status_code, 401)

    def test_new_item_belongs_to_its_creator(self):
        item = self.create_item('alice', is_featured=True, owner=999)

        self.assertEqual(item['owner']['user']['username'], 'Alice')
        self.assertFalse(item['is_featured'])

    def test_only_the_owner_can_change_an_item(self):
        url = f"/api/items/{self.create_item('alice')['id']}/"

        self.sign_in('bob')
        self.assertEqual(self.client.patch(url, {'name': 'Mine'}).status_code, 403)
        self.assertEqual(self.client.delete(url).status_code, 403)

        self.sign_in('alice')
        self.assertEqual(self.client.patch(url, {'name': 'Renamed'}).status_code, 200)
        self.assertEqual(self.client.delete(url).status_code, 204)

    def test_items_without_an_owner_are_read_only(self):
        item = ClothingItem.objects.create(**self.item_data)
        self.sign_in('bob')
        self.assertEqual(self.client.delete(f'/api/items/{item.id}/').status_code, 403)

    def test_filtering(self):
        self.create_item('alice', name='A', type='men', category='top')
        self.create_item('alice', name='B', type='women', category='top')
        self.create_item('alice', name='C', type='women', category='footwear')

        def names(query):
            return [item['name'] for item in self.client.get(f'/api/items/{query}').data]

        self.assertEqual(names(''), ['C', 'B', 'A'])
        self.assertEqual(names('?type=women'), ['C', 'B'])
        self.assertEqual(names('?type=women&category=top'), ['B'])
        self.assertEqual(names('?type=unknown'), [])

    def test_emails_are_not_public(self):
        item = self.create_item('alice')
        self.sign_out()

        for url in (
            '/api/items/',
            f"/api/items/{item['id']}/",
            f"/api/profiles/{item['owner']['id']}/",
            f"/api/profiles/{item['owner']['id']}/get_user_items/",
        ):
            with self.subTest(url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                self.assertNotContains(response, 'alice@example.com')

    def test_image_upload_returns_an_absolute_url(self):
        item = self.create_item('alice', image=make_image())
        listed = self.client.get(f"/api/profiles/{item['owner']['id']}/get_user_items/").data[0]

        self.assertTrue(item['image'].startswith('http://testserver/media/'))
        self.assertEqual(listed['image'], item['image'])

    def test_oversized_image_is_rejected(self):
        self.sign_in('alice')
        with patch('rewear.serializers.MAX_IMAGE_SIZE', 10):
            response = self.client.post('/api/items/', {**self.item_data, 'image': make_image()})
        self.assertEqual(response.status_code, 400)


class UserProfileTests(ApiTestCase):
    def setUp(self):
        super().setUp()
        self.sign_in('alice')
        self.url = f"/api/profiles/{self.client.get('/api/profiles/me/').data['id']}/"

    def test_owner_can_edit_bio_but_not_points(self):
        response = self.client.patch(self.url, {'bio': 'Hello', 'points': 9999})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['bio'], 'Hello')
        self.assertEqual(UserProfile.objects.get().points, 0)

    def test_other_people_cannot_edit_a_profile(self):
        self.sign_in('bob')
        self.assertEqual(self.client.patch(self.url, {'bio': 'Hacked'}).status_code, 403)
        response = self.client.post(f'{self.url}upload_profile_picture/', {'profile_picture': make_image()})
        self.assertEqual(response.status_code, 403)

    def test_profiles_cannot_be_deleted_or_listed(self):
        self.assertEqual(self.client.delete(self.url).status_code, 405)
        self.assertEqual(self.client.get('/api/profiles/').status_code, 404)

    def test_profile_picture_upload(self):
        self.assertIsNone(self.client.get(self.url).data['profile_picture_url'])

        url = f'{self.url}upload_profile_picture/'
        response = self.client.post(url, {'profile_picture': make_image()})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['profile_picture_url'].startswith('http://testserver/media/'))

        fake = SimpleUploadedFile('x.png', b'<script>', content_type='image/png')
        self.assertEqual(self.client.post(url, {'profile_picture': fake}).status_code, 400)
        self.assertEqual(self.client.post(url).status_code, 400)
