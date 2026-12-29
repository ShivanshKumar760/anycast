from django.core.cache import cache
from rest_framework.test import APITestCase


class BlogFlowTests(APITestCase):
    def setUp(self):
        cache.clear()  # reset rate limits between tests

    def signup(self, username):
        creds = {"username": username, "password": "s3cure-Passw0rd!"}
        self.assertEqual(self.client.post("/api/auth/register/", creds).status_code, 201)
        return self.client.post("/api/auth/login/", creds).data

    def bearer(self, token):
        return {"HTTP_AUTHORIZATION": f"Bearer {token}"}

    def test_crud_and_ownership(self):
        alice, bob = self.signup("alice"), self.signup("bob")
        post = {"title": "Hello", "body": "World"}

        self.assertEqual(self.client.post("/api/posts/", post).status_code, 401)
        created = self.client.post("/api/posts/", post, **self.bearer(alice["access"]))
        self.assertEqual(created.status_code, 201)
        url = f"/api/posts/{created.data['id']}/"

        self.assertEqual(self.client.get("/api/posts/").data["count"], 1)
        self.assertEqual(
            self.client.delete(url, **self.bearer(bob["access"])).status_code, 403
        )
        patched = self.client.patch(url, {"title": "Hi"}, **self.bearer(alice["access"]))
        self.assertEqual(patched.data["title"], "Hi")
        self.assertEqual(
            self.client.delete(url, **self.bearer(alice["access"])).status_code, 204
        )

    def test_tokens(self):
        tokens = self.signup("carol")
        me = "/api/auth/me/"
        self.assertEqual(self.client.get(me, **self.bearer(tokens["access"])).status_code, 200)
        # a refresh token must not work as an access token
        self.assertEqual(self.client.get(me, **self.bearer(tokens["refresh"])).status_code, 401)

        body = {"refresh": tokens["refresh"]}
        rotated = self.client.post("/api/auth/refresh/", body)
        self.assertEqual(rotated.status_code, 200)
        self.assertEqual(self.client.post("/api/auth/refresh/", body).status_code, 401)

        body = {"refresh": rotated.data["refresh"]}
        self.assertEqual(self.client.post("/api/auth/logout/", body).status_code, 204)
        self.assertEqual(self.client.post("/api/auth/refresh/", body).status_code, 401)