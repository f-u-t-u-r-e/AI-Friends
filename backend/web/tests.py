import os
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APITestCase

from web.models.character import Character
from web.models.friend import Friend, Message
from web.models.user import UserProfile
from web.views.friend.message.chat.chat import MessageChatView


def make_image_file(name):
    # Tiny valid GIF payload is enough for ImageField tests.
    payload = (
        b"GIF89a\x01\x00\x01\x00\x80\x00\x00"
        b"\x00\x00\x00\xff\xff\xff!\xf9\x04\x01"
        b"\x00\x00\x00\x00,\x00\x00\x00\x00\x01\x00"
        b"\x01\x00\x00\x02\x02D\x01\x00;"
    )
    return SimpleUploadedFile(name, payload, content_type="image/gif")


def collect_sse_events(streaming_response):
    chunks = []
    for chunk in streaming_response.streaming_content:
        if isinstance(chunk, bytes):
            chunks.append(chunk.decode("utf-8"))
        else:
            chunks.append(chunk)

    raw = "".join(chunks)
    events = []
    for line in raw.splitlines():
        if not line.startswith("data: "):
            continue
        data = line[6:]
        if data == "[DONE]":
            events.append({"done": True})
            continue
        events.append({"raw": data})
    return events


class AccountApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="alice", password="pw123456")
        UserProfile.objects.create(user=self.user)

    def test_login_invalid_credentials(self):
        response = self.client.post(
            "/api/user/account/login/",
            {"username": "alice", "password": "bad-password"},
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["result"], "error")
        self.assertEqual(response.data["error_code"], "INVALID_CREDENTIALS")
        self.assertIn("request_id", response.data)

    def test_refresh_token_missing(self):
        response = self.client.post(
            "/api/user/account/refresh_token/",
            {},
            format="json",
        )

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.data["result"], "error")
        self.assertEqual(response.data["error_code"], "AUTH_EXPIRED")
        self.assertIn("request_id", response.data)


class BaseAuthenticatedAPITestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="alice", password="pw123456")
        self.user_profile = UserProfile.objects.create(user=self.user)

        self.author = User.objects.create_user(username="author", password="pw123456")
        self.author_profile = UserProfile.objects.create(user=self.author)

        self.character = Character.objects.create(
            author=self.author_profile,
            name="AI Friend",
            photo=make_image_file("avatar.gif"),
            profile="A helpful friend",
            background_image=make_image_file("bg.gif"),
        )
        self.friend = Friend.objects.create(
            me=self.user_profile,
            character=self.character,
        )

        self.client.force_authenticate(user=self.user)


class GetHistoryApiTests(BaseAuthenticatedAPITestCase):
    def test_get_history_success(self):
        m1 = Message.objects.create(
            friend=self.friend,
            user_message="u1",
            input="[]",
            output="a1",
        )
        m2 = Message.objects.create(
            friend=self.friend,
            user_message="u2",
            input="[]",
            output="a2",
        )

        response = self.client.get(
            "/api/friend/message/get_history/",
            {"friend_id": self.friend.id, "last_message_id": 0},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["result"], "success")
        self.assertIn("request_id", response.data)
        self.assertEqual(len(response.data["messages"]), 2)
        self.assertEqual(response.data["messages"][0]["id"], m2.id)
        self.assertEqual(response.data["messages"][1]["id"], m1.id)

    def test_get_history_invalid_params(self):
        response = self.client.get(
            "/api/friend/message/get_history/",
            {"friend_id": "bad", "last_message_id": 0},
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["result"], "error")
        self.assertEqual(response.data["error_code"], "INVALID_PARAMS")
        self.assertIn("request_id", response.data)


class CharacterConfigApiTests(BaseAuthenticatedAPITestCase):
    def test_create_character_requires_persona_model_and_api(self):
        response = self.client.post(
            "/api/create/character/create/",
            {
                "name": "My AI",
                "profile": "public profile",
                "photo": make_image_file("avatar.gif"),
                "background_image": make_image_file("bg.gif"),
            },
            format="multipart",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["result"], "error")
        self.assertEqual(response.data["error_code"], "INVALID_PARAMS")
        self.assertIn("request_id", response.data)

    def test_create_and_get_single_character_with_model_config(self):
        create_response = self.client.post(
            "/api/create/character/create/",
            {
                "name": "My AI",
                "profile": "public profile",
                "persona": "always calm and concise",
                "model_name": "gpt-4.1-mini",
                "api_base": "https://example.com/v1",
                "api_key": "secret-key",
                "photo": make_image_file("avatar.gif"),
                "background_image": make_image_file("bg.gif"),
            },
            format="multipart",
        )

        self.assertEqual(create_response.status_code, 200)
        self.assertEqual(create_response.data["result"], "success")
        self.assertIn("request_id", create_response.data)
        self.assertIn("character_id", create_response.data)

        character = Character.objects.filter(author=self.user_profile, name="My AI").order_by("-id").first()
        self.assertIsNotNone(character)

        get_response = self.client.get(
            "/api/create/character/get_single/",
            {"character_id": character.id},
        )
        self.assertEqual(get_response.status_code, 200)
        self.assertEqual(get_response.data["result"], "success")
        self.assertIn("request_id", get_response.data)
        self.assertEqual(get_response.data["character"]["persona"], "always calm and concise")
        self.assertEqual(get_response.data["character"]["model_name"], "gpt-4.1-mini")
        self.assertEqual(get_response.data["character"]["api_base"], "https://example.com/v1")
        self.assertTrue(get_response.data["character"]["has_api_key"])
        self.assertTrue(get_response.data["character"]["api_key_masked"].startswith("secr"))
        self.assertTrue(get_response.data["character"]["api_key_masked"].endswith("-key"))
        self.assertNotIn("api_key", get_response.data["character"])

    def test_update_character_api_key_missing_keeps_value_and_empty_clears_value(self):
        character = Character.objects.create(
            author=self.user_profile,
            name="My AI",
            photo=make_image_file("avatar.gif"),
            profile="public profile",
            persona="always calm and concise",
            model_name="gpt-4.1-mini",
            api_base="https://example.com/v1",
            api_key="secret-key",
            background_image=make_image_file("bg.gif"),
        )

        keep_response = self.client.post(
            "/api/create/character/update/",
            {
                "character_id": character.id,
                "name": "My AI Updated",
                "profile": "public profile updated",
                "persona": "always calm and concise",
                "model_name": "gpt-4.1-mini",
                "api_base": "https://example.com/v1",
            },
            format="multipart",
        )
        self.assertEqual(keep_response.status_code, 200)
        self.assertEqual(keep_response.data["result"], "success")
        self.assertIn("request_id", keep_response.data)
        character.refresh_from_db()
        self.assertEqual(character.api_key, "secret-key")

        clear_response = self.client.post(
            "/api/create/character/update/",
            {
                "character_id": character.id,
                "name": "My AI Updated",
                "profile": "public profile updated",
                "persona": "always calm and concise",
                "model_name": "gpt-4.1-mini",
                "api_base": "https://example.com/v1",
                "api_key": "",
            },
            format="multipart",
        )
        self.assertEqual(clear_response.status_code, 200)
        self.assertEqual(clear_response.data["result"], "success")
        self.assertIn("request_id", clear_response.data)
        character.refresh_from_db()
        self.assertEqual(character.api_key, "")


class ChatApiTests(BaseAuthenticatedAPITestCase):
    def test_chat_empty_message(self):
        response = self.client.post(
            "/api/friend/message/chat/",
            {"friend_id": self.friend.id, "message": "   "},
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["result"], "error")
        self.assertEqual(response.data["error_code"], "EMPTY_MESSAGE")
        self.assertIn("request_id", response.data)

    def test_chat_missing_friend(self):
        response = self.client.post(
            "/api/friend/message/chat/",
            {"friend_id": 999999, "message": "hi"},
            format="json",
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.data["result"], "error")
        self.assertEqual(response.data["error_code"], "FRIEND_NOT_FOUND")
        self.assertIn("request_id", response.data)

    def test_chat_missing_upstream_config(self):
        with patch.dict(os.environ, {"API_KEY": "", "API_BASE": ""}, clear=False):
            response = self.client.post(
                "/api/friend/message/chat/",
                {"friend_id": self.friend.id, "message": "hi"},
                format="json",
            )

        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.data["result"], "error")
        self.assertEqual(response.data["error_code"], "UPSTREAM_CONFIG_MISSING")
        self.assertIn("request_id", response.data)

    def test_chat_stream_success_and_persist_message(self):
        async def fake_run_text_tasks(_self, _app, _inputs, mq):
            mq.put_nowait({"type": "content", "content": "你好"})
            mq.put_nowait(
                {
                    "type": "usage",
                    "usage": {
                        "input_tokens": 10,
                        "output_tokens": 20,
                        "total_tokens": 30,
                    },
                }
            )

        with patch.dict(
            os.environ,
            {"API_KEY": "k", "API_BASE": "https://example.com"},
            clear=False,
        ):
            with patch("web.views.friend.message.chat.chat.ChatGraph.create_app", return_value=object()):
                with patch.object(MessageChatView, "run_text_tasks", new=fake_run_text_tasks):
                    with patch("web.views.friend.message.chat.chat.update_memory") as mock_update_memory:
                        response = self.client.post(
                            "/api/friend/message/chat/",
                            {"friend_id": self.friend.id, "message": "hello"},
                            format="json",
                        )
                        events = collect_sse_events(response)

        self.assertEqual(response.status_code, 200)
        self.assertTrue(any("raw" in event and '"content": "你好"' in event["raw"] for event in events))
        self.assertTrue(any(event.get("done") for event in events))
        self.assertEqual(Message.objects.filter(friend=self.friend).count(), 1)
        message = Message.objects.get(friend=self.friend)
        self.assertEqual(message.output, "你好")
        self.assertEqual(message.total_tokens, 30)
        mock_update_memory.assert_called_once()

    def test_chat_stream_text_only_with_character_model_config(self):
        self.character.model_name = "gpt-4.1-mini"
        self.character.api_base = "https://example.com/v1"
        self.character.api_key = "secret-key"
        self.character.save()

        async def fake_run_text_tasks(_self, _app, _inputs, mq):
            mq.put_nowait({"type": "content", "content": "纯文字回复"})
            mq.put_nowait(
                {
                    "type": "usage",
                    "usage": {
                        "input_tokens": 5,
                        "output_tokens": 6,
                        "total_tokens": 11,
                    },
                }
            )

        with patch.dict(os.environ, {"API_KEY": "", "API_BASE": ""}, clear=False):
            with patch("web.views.friend.message.chat.chat.ChatGraph.create_app", return_value=object()):
                with patch.object(MessageChatView, "run_text_tasks", new=fake_run_text_tasks):
                    response = self.client.post(
                        "/api/friend/message/chat/",
                        {"friend_id": self.friend.id, "message": "hello"},
                        format="json",
                    )
                    events = collect_sse_events(response)

        self.assertEqual(response.status_code, 200)
        self.assertTrue(any("raw" in event and '"content": "纯文字回复"' in event["raw"] for event in events))
        self.assertTrue(any(event.get("done") for event in events))

    def test_chat_stream_upstream_error_when_text_fail(self):
        async def fake_run_text_tasks(_self, _app, _inputs, _mq):
            raise RuntimeError("fallback boom")

        with patch.dict(
            os.environ,
            {"API_KEY": "k", "API_BASE": "https://example.com"},
            clear=False,
        ):
            with patch("web.views.friend.message.chat.chat.ChatGraph.create_app", return_value=object()):
                with patch.object(MessageChatView, "run_text_tasks", new=fake_run_text_tasks):
                    response = self.client.post(
                        "/api/friend/message/chat/",
                        {"friend_id": self.friend.id, "message": "hello"},
                        format="json",
                    )
                    events = collect_sse_events(response)

        self.assertEqual(response.status_code, 200)
        self.assertTrue(any("raw" in event and '"error_code": "CHAT_STREAM_ERROR"' in event["raw"] for event in events))
        self.assertTrue(any(event.get("done") for event in events))
        self.assertEqual(Message.objects.filter(friend=self.friend).count(), 0)
