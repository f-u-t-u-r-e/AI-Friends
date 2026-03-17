import os


DEFAULT_MODEL_NAME = 'deepseek-v3.2'


def _safe_strip(value):
    return (value or '').strip()


def resolve_character_model_config(character):
    character_api_key = _safe_strip(getattr(character, 'api_key', ''))
    character_api_base = _safe_strip(getattr(character, 'api_base', ''))
    character_model_name = _safe_strip(getattr(character, 'model_name', ''))

    api_key = character_api_key or _safe_strip(os.getenv('API_KEY'))
    api_base = character_api_base or _safe_strip(os.getenv('API_BASE'))
    model_name = character_model_name or _safe_strip(os.getenv('MODEL_NAME')) or DEFAULT_MODEL_NAME

    return {
        'api_key': api_key,
        'api_base': api_base,
        'model_name': model_name,
    }
