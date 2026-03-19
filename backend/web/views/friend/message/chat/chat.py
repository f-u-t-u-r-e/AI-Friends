import asyncio
import json
import threading
from queue import Queue

from django.http import StreamingHttpResponse
from langchain_core.messages import AIMessage, BaseMessageChunk, HumanMessage, SystemMessage
from rest_framework.permissions import IsAuthenticated
from rest_framework.renderers import BaseRenderer
from rest_framework.views import APIView

from web.models.friend import Friend, Message, SystemPrompt
from web.views.serializers import ChatRequestSerializer, first_error_message
from web.views.friend.message.chat.graph import ChatGraph
from web.views.friend.message.memory.update import update_memory
from web.views.utils.api_response import error_payload, error_response, new_request_id
from web.views.utils.model_config import resolve_character_model_config


class SSERenderer(BaseRenderer):
    media_type = 'text/event-stream'
    format = 'txt'

    def render(self, data, accepted_media_type=None, renderer_context=None):
        return data


def add_system_prompt(state, friend):
    msgs = state['messages']
    system_prompts = SystemPrompt.objects.filter(title='回复').order_by('order_number')
    prompt = ''
    for sp in system_prompts:
        prompt += sp.prompt
    prompt += f'\n【角色介绍】\n{friend.character.profile}\n'
    prompt += f'【角色人设】\n{friend.character.persona}\n'
    prompt += f'【长期记忆】\n{friend.memory}\n'
    return {'messages': [SystemMessage(prompt)] + msgs}


def add_recent_messages(state, friend):
    msgs = state['messages']
    message_raw = list(Message.objects.filter(friend=friend).order_by('-id')[:10])
    message_raw.reverse()
    messages = []
    for m in message_raw:
        messages.append(HumanMessage(m.user_message))
        messages.append(AIMessage(m.output))
    return {'messages': msgs[:1] + messages + msgs[-1:]}


class MessageChatView(APIView):
    permission_classes = [IsAuthenticated]
    renderer_classes = [SSERenderer]

    def post(self, request):
        request_id = new_request_id()
        serializer = ChatRequestSerializer(data=request.data)
        if not serializer.is_valid():
            message_errors = serializer.errors.get('message') if isinstance(serializer.errors, dict) else None
            if message_errors and getattr(message_errors[0], 'code', '') == 'blank':
                return error_response(
                    error_code='EMPTY_MESSAGE',
                    message='消息不能为空',
                    request_id=request_id,
                )
            return error_response(
                error_code='INVALID_PARAMS',
                message=first_error_message(serializer.errors) or '请求参数不合法',
                request_id=request_id,
            )
        friend_id = serializer.validated_data['friend_id']
        message = serializer.validated_data['message']

        friend = Friend.objects.filter(pk=friend_id, me__user=request.user).select_related('character').first()
        if friend is None:
            return error_response(
                error_code='FRIEND_NOT_FOUND',
                message='好友不存在',
                request_id=request_id,
                status=404,
            )

        character = friend.character
        model_config = resolve_character_model_config(character)
        model_name = model_config['model_name']
        llm_api_key = model_config['api_key']
        llm_api_base = model_config['api_base']
        if not llm_api_key or not llm_api_base:
            return error_response(
                error_code='UPSTREAM_CONFIG_MISSING',
                message='缺少模型服务配置',
                request_id=request_id,
                status=500,
            )

        try:
            app = ChatGraph.create_app(
                model_name=model_name,
                api_key=llm_api_key,
                api_base=llm_api_base,
            )
        except Exception:
            return error_response(
                error_code='UPSTREAM_INIT_FAILED',
                message='聊天服务初始化失败',
                request_id=request_id,
                status=502,
            )

        inputs = {'messages': [HumanMessage(message)]}
        inputs = add_system_prompt(inputs, friend)
        inputs = add_recent_messages(inputs, friend)

        response = StreamingHttpResponse(
            self.event_stream(
                app=app,
                inputs=inputs,
                friend=friend,
                message=message,
                request_id=request_id,
            ),
            content_type='text/event-stream',
        )
        response['Cache-Control'] = 'no-cache'
        response['X-Accel-Buffering'] = 'no'
        response['X-Request-ID'] = request_id
        return response

    @staticmethod
    def _sse_data(payload):
        return f'data: {json.dumps(payload, ensure_ascii=False)}\n\n'

    async def run_text_tasks(self, app, inputs, mq):
        try:
            async for msg, _ in app.astream(inputs, stream_mode='messages'):
                if not isinstance(msg, BaseMessageChunk):
                    continue
                if msg.content:
                    mq.put_nowait({'type': 'content', 'content': msg.content})
                if hasattr(msg, 'usage_metadata') and msg.usage_metadata:
                    mq.put_nowait({'type': 'usage', 'usage': msg.usage_metadata})
        except Exception:
            mq.put_nowait({
                'type': 'error',
                'error_code': 'UPSTREAM_ERROR',
                'message': '模型响应失败，请稍后重试',
            })

    def work(self, app, inputs, mq):
        try:
            asyncio.run(self.run_text_tasks(app, inputs, mq))
        except Exception:
            mq.put_nowait({
                'type': 'error',
                'error_code': 'CHAT_STREAM_ERROR',
                'message': '聊天服务暂时不可用，请稍后重试',
            })
        finally:
            mq.put_nowait(None)

    @staticmethod
    def _serialize_inputs(inputs):
        serialized = []
        for msg in inputs['messages']:
            if hasattr(msg, 'model_dump'):
                serialized.append(msg.model_dump())
            else:
                serialized.append({
                    'type': getattr(msg, 'type', 'unknown'),
                    'content': getattr(msg, 'content', ''),
                })
        return serialized

    def event_stream(self, app, inputs, friend, message, request_id):
        mq = Queue()
        thread = threading.Thread(
            target=self.work,
            args=(app, inputs, mq),
            daemon=True,
        )
        thread.start()

        full_output = ''
        full_usage = {}
        has_error = False

        while True:
            msg = mq.get()
            if msg is None:
                break

            msg_type = msg.get('type')
            if msg_type == 'content':
                full_output += msg['content']
                yield self._sse_data({'content': msg['content'], 'request_id': request_id})
            elif msg_type == 'usage':
                full_usage = msg['usage']
            elif msg_type == 'error' and not has_error:
                has_error = True
                yield self._sse_data(
                    error_payload(
                        error_code=msg.get('error_code', 'CHAT_STREAM_ERROR'),
                        message=msg.get('message', '聊天服务暂时不可用，请稍后重试'),
                        request_id=request_id,
                    )
                )

        yield 'data: [DONE]\n\n'

        if has_error or not full_output.strip():
            return

        input_tokens = full_usage.get('input_tokens', 0)
        output_tokens = full_usage.get('output_tokens', 0)
        total_tokens = full_usage.get('total_tokens', 0)

        Message.objects.create(
            friend=friend,
            user_message=message[:500],
            input=json.dumps(self._serialize_inputs(inputs), ensure_ascii=False)[:10000],
            output=full_output[:500],
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            total_tokens=total_tokens,
        )

        try:
            update_memory(friend)
        except Exception:
            pass
