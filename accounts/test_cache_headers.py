from django.test import TestCase


class CacheHeaderTests(TestCase):
    def test_auth_pages_are_never_cached_by_shared_proxies(self):
        for url in ['/accounts/login/', '/accounts/forgot-password/', '/healthz/']:
            cc = self.client.get(url)['Cache-Control']
            self.assertIn('no-cache', cc, url)
            self.assertTrue('private' in cc or 'no-store' in cc, url)

    def test_each_visitor_gets_their_own_csrf_token(self):
        a = self.client_class().get('/accounts/forgot-password/')
        b = self.client_class().get('/accounts/forgot-password/')
        self.assertNotEqual(a.cookies['csrftoken'].value, b.cookies['csrftoken'].value)
