from rest_framework import serializers


def first_error_message(errors):
    if isinstance(errors, dict):
        if not errors:
            return ''
        return first_error_message(next(iter(errors.values())))
    if isinstance(errors, (list, tuple)):
        if not errors:
            return ''
        return first_error_message(errors[0])
    return str(errors)


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150, trim_whitespace=True)
    password = serializers.CharField(max_length=128, trim_whitespace=True)


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150, trim_whitespace=True)
    password = serializers.CharField(max_length=128, trim_whitespace=True)


class UpdateProfileSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150, trim_whitespace=True)
    profile = serializers.CharField(max_length=500, trim_whitespace=True)


class HomepageQuerySerializer(serializers.Serializer):
    items_count = serializers.IntegerField(min_value=0, default=0)
    search_query = serializers.CharField(required=False, allow_blank=True, trim_whitespace=True, max_length=200)


class CharacterListQuerySerializer(serializers.Serializer):
    user_id = serializers.IntegerField(min_value=1)
    items_count = serializers.IntegerField(min_value=0, default=0)


class CharacterGetSingleQuerySerializer(serializers.Serializer):
    character_id = serializers.IntegerField(min_value=1)


class CharacterCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=50, trim_whitespace=True)
    profile = serializers.CharField(max_length=100000, trim_whitespace=True)
    persona = serializers.CharField(max_length=5000, trim_whitespace=True)
    model_name = serializers.CharField(max_length=100, trim_whitespace=True)
    api_base = serializers.CharField(max_length=500, trim_whitespace=True)
    api_key = serializers.CharField(max_length=500, trim_whitespace=True)


class CharacterUpdateSerializer(serializers.Serializer):
    character_id = serializers.IntegerField(min_value=1)
    name = serializers.CharField(max_length=50, trim_whitespace=True)
    profile = serializers.CharField(max_length=100000, trim_whitespace=True)
    persona = serializers.CharField(max_length=5000, trim_whitespace=True)
    model_name = serializers.CharField(max_length=100, trim_whitespace=True)
    api_base = serializers.CharField(max_length=500, trim_whitespace=True)
    api_key = serializers.CharField(max_length=500, trim_whitespace=True, required=False, allow_blank=True)


class CharacterRemoveSerializer(serializers.Serializer):
    character_id = serializers.IntegerField(min_value=1)


class FriendGetOrCreateSerializer(serializers.Serializer):
    character_id = serializers.IntegerField(min_value=1)


class FriendRemoveSerializer(serializers.Serializer):
    friend_id = serializers.IntegerField(min_value=1)


class FriendListQuerySerializer(serializers.Serializer):
    items_count = serializers.IntegerField(min_value=0, default=0)


class ChatRequestSerializer(serializers.Serializer):
    friend_id = serializers.IntegerField(min_value=1)
    message = serializers.CharField(max_length=500, trim_whitespace=True)


class MessageHistoryQuerySerializer(serializers.Serializer):
    friend_id = serializers.IntegerField(min_value=1)
    last_message_id = serializers.IntegerField(min_value=0, default=0)
