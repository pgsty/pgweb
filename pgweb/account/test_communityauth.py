import base64
import hmac
import json
import secrets
import time
from unittest.mock import patch

from django.contrib.auth.models import User
from django.db import connection
from django.test import Client, TestCase

from tools.communityauth.sample.django import auth
from .models import CommunityAuthOrg, CommunityAuthSite, SecondaryEmail


class CommunityAuthTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.key = secrets.token_bytes(32)
        cls.site = CommunityAuthSite.objects.create(
            name='测试站点', org=CommunityAuthOrg.objects.create(orgname='测试组织'),
            cryptkey=base64.b64encode(cls.key).decode('ascii'), version=3,
            redirecturl='https://example.test/auth/',
        )
        cls.user = User.objects.create_user('reader', 'reader@example.test', first_name='小明', last_name='张')
        User.objects.create_user('inactive', 'inactive@example.test', first_name='小明', is_active=False)
        SecondaryEmail.objects.create(user=cls.user, email='other@example.test', confirmed=True)
        SecondaryEmail.objects.create(user=cls.user, email='pending@example.test')

    def setUp(self):
        self.client = Client(enforce_csrf_checks=True)
        self.base = f'/account/auth/{self.site.pk}/'

    def test_django_client_search_and_subscription(self):
        # Keep the sample client's serialization and response decryption in the round trip.
        def post(url, *, data, headers, timeout):
            self.assertEqual(timeout, 10)
            response = self.client.post(url, data, content_type=headers['Content-Type'],
                                        HTTP_X_PGAUTH_SIG=headers['X-pgauth-sig'].decode('ascii'))
            self.assertEqual(response.status_code, 201 if url.endswith('subscribe/') else 200)
            return response

        with self.settings(PGAUTH_REDIRECT=self.base, PGAUTH_KEY=self.site.cryptkey), \
                patch.object(auth.requests, 'post', side_effect=post):
            expected = [{'u': 'reader', 'e': 'reader@example.test', 'f': '小明', 'l': '张', 'se': ['other@example.test']}]
            self.assertEqual(auth.user_search(searchterm='小明'), expected)
            self.assertEqual(auth.user_search(userid='reader'), expected)
            auth.subscribe_to_user_changes('reader')

        with connection.cursor() as cursor:
            cursor.execute('SELECT user_id, site_id FROM account_communityauthchangelog')
            self.assertEqual(cursor.fetchall(), [(self.user.pk, self.site.pk)])

    def test_only_signed_posts_are_accepted(self):
        for endpoint in ('search/', 'subscribe/'):
            with self.subTest(endpoint=endpoint):
                url = self.base + endpoint
                response = self.client.get(url, {'u': 'reader'})
                self.assertEqual(response.status_code, 405)
                self.assertEqual(response['Allow'], 'POST')
                body = {'ts': int(time.time()), 'u': 'reader'}
                self.assertEqual(self.client.post(url, body, content_type='application/json').status_code, 401)
                response = self.client.post(url, body, content_type='application/json', HTTP_X_PGAUTH_SIG='!')
                self.assertEqual(response.status_code, 400)
                with self.settings(PGAUTH_KEY=self.site.cryptkey):
                    signed, signature = auth._sign_pgauth_request({'u': 'reader'})
                response = self.client.post(url, signed + b' ', content_type='application/json',
                                            HTTP_X_PGAUTH_SIG=signature.decode('ascii'))
                self.assertEqual(response.status_code, 401)

    def signed_post(self, endpoint, body):
        signature = base64.b64encode(hmac.digest(self.key, body, 'sha512')).decode('ascii')
        return self.client.post(self.base + endpoint, body, content_type='application/json', HTTP_X_PGAUTH_SIG=signature)

    def test_timestamp_window_and_malformed_bodies(self):
        now = int(time.time())
        for endpoint in ('search/', 'subscribe/'):
            for body, status in (
                (b'{', 400), (b'[]', 400), (b'{"u": "reader"}', 403),
                (b'{"ts": "0", "u": "reader"}', 403),
                (json.dumps({'ts': now - 360, 'u': 'reader'}).encode(), 403),
                (json.dumps({'ts': now + 360, 'u': 'reader'}).encode(), 403),
                (json.dumps({'ts': now, 'u': ['reader']}).encode(), 400),
            ):
                with self.subTest(endpoint=endpoint, body=body):
                    self.assertEqual(self.signed_post(endpoint, body).status_code, status)

    def test_search_filters_use_only_the_signed_body(self):
        for field, value in (('e', 'READER@'), ('n', '小明')):
            with self.subTest(field=field), patch('pgweb.account.views._encrypt_site_response', return_value='ok') as encrypt:
                body = json.dumps({'ts': int(time.time()), field: value}).encode()
                response = self.signed_post('search/?s=unrelated', body)
                self.assertEqual(response.status_code, 200)
                self.assertEqual([row['u'] for row in json.loads(encrypt.call_args.args[1])], ['reader'])
