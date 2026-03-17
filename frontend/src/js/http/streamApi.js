import { fetchEventSource } from '@microsoft/fetch-event-source'

import api from '@/js/http/api.js'
import { API_BASE_URL } from '@/js/http/baseUrl.js'
import { useUserStore } from '@/stores/user.js'
import {
  AppError,
  ErrorCodes,
  isAppError,
  mapHttpErrorCode,
  normalizeAxiosError,
} from '@/js/http/httpError.js'

const INTERNAL_CODES = {
  TOKEN_REFRESHED: 'TOKEN_REFRESHED',
}

function normalizeStreamError(error, { timedOut = false, aborted = false } = {}) {
  if (isAppError(error)) return error

  if (timedOut) {
    return new AppError(ErrorCodes.NETWORK_TIMEOUT, '请求超时，请稍后重试', { cause: error })
  }

  if (aborted || error?.name === 'AbortError') {
    return new AppError(ErrorCodes.REQUEST_ABORTED, '请求已取消', { cause: error })
  }

  return new AppError(ErrorCodes.NETWORK_ERROR, '网络异常，请检查连接后重试', { cause: error })
}

async function parseErrorResponse(response) {
  const contentType = response.headers.get('content-type') || ''
  if (!contentType.includes('application/json')) {
    return {}
  }

  try {
    return await response.json()
  } catch {
    return {}
  }
}

function defaultShouldRetry(error, context) {
  if (error.code === INTERNAL_CODES.TOKEN_REFRESHED) return true
  if (error.code === ErrorCodes.NETWORK_TIMEOUT) return true
  if (error.code === ErrorCodes.NETWORK_ERROR && !context.receivedPayload) return true
  if (error.code === ErrorCodes.SERVER_ERROR && !context.receivedPayload) return true
  return false
}

export default async function streamApi(url, options = {}) {
  const userStore = useUserStore()
  const maxAttempts = Math.max(1, options.maxAttempts ?? 2)
  const timeoutMs = options.timeoutMs ?? 30000
  const shouldRetry = options.shouldRetry || defaultShouldRetry

  let lastError = null

  for (let attempt = 1; attempt <= maxAttempts; attempt += 1) {
    let receivedPayload = false
    let timedOut = false

    const controller = new AbortController()
    const timeoutId = setTimeout(() => {
      timedOut = true
      controller.abort('timeout')
    }, timeoutMs)

    const externalSignal = options.signal
    let externalAbortListener = null
    if (externalSignal) {
      externalAbortListener = () => controller.abort('external_abort')
      externalSignal.addEventListener('abort', externalAbortListener, { once: true })
    }

    try {
      await fetchEventSource(API_BASE_URL + url, {
        method: options.method || 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...options.headers,
        },
        body: JSON.stringify(options.body || {}),
        signal: controller.signal,
        openWhenHidden: true,
        fetch: (input, init) => {
          const token = options.getAccessToken?.()
          const headers = new Headers(init.headers || {})
          if (token) {
            headers.set('Authorization', `Bearer ${token}`)
          }
          return fetch(input, {
            ...init,
            headers,
          })
        },

        async onopen(response) {
          if (response.status === 401) {
            try {
              const refreshRes = await api.post('/api/user/account/refresh_token/', {})
              userStore.setAccessToken(refreshRes.data.access)
              throw new AppError(INTERNAL_CODES.TOKEN_REFRESHED, '登录状态已刷新，正在重试')
            } catch (refreshErr) {
              const appErr = normalizeAxiosError(refreshErr)
              if (appErr.code === ErrorCodes.AUTH_EXPIRED) {
                window.dispatchEvent(new CustomEvent('auth:expired'))
              }
              throw appErr
            }
          }

          const contentType = response.headers.get('content-type') || ''
          if (!response.ok || !contentType.includes('text/event-stream')) {
            const data = await parseErrorResponse(response)
            const code = mapHttpErrorCode(response.status, data.error_code)
            throw new AppError(
              code,
              data.message || data.result || `请求失败(${response.status})`,
              {
                status: response.status,
                requestId: data.request_id || null,
                backendCode: data.error_code || null,
              },
            )
          }
        },

        onmessage(msg) {
          if (msg.data === '[DONE]') {
            options.onmessage?.(null, true)
            return
          }

          try {
            const data = JSON.parse(msg.data)
            if (data.result === 'error') {
              const code = data.error_code
                ? mapHttpErrorCode(200, data.error_code)
                : ErrorCodes.UNKNOWN_ERROR

              throw new AppError(
                code,
                data.message || '请求失败，请稍后重试',
                {
                  requestId: data.request_id || null,
                  backendCode: data.error_code || null,
                },
              )
            }

            if (data.content) {
              receivedPayload = true
            }
            options.onmessage?.(data, false)
          } catch (err) {
            if (isAppError(err)) {
              throw err
            }
            throw new AppError(ErrorCodes.UNKNOWN_ERROR, '流式响应解析失败', { cause: err })
          }
        },

        onerror(err) {
          throw err
        },

        onclose() {
          options.onclose?.()
        },
      })

      clearTimeout(timeoutId)
      if (externalSignal && externalAbortListener) {
        externalSignal.removeEventListener('abort', externalAbortListener)
      }
      return
    } catch (rawErr) {
      clearTimeout(timeoutId)
      if (externalSignal && externalAbortListener) {
        externalSignal.removeEventListener('abort', externalAbortListener)
      }

      const abortedByUser = controller.signal.aborted && !timedOut
      const appErr = normalizeStreamError(rawErr, {
        timedOut,
        aborted: abortedByUser,
      })

      lastError = appErr
      if (appErr.code === INTERNAL_CODES.TOKEN_REFRESHED && attempt < maxAttempts) {
        continue
      }

      options.onerror?.(appErr, {
        attempt,
        maxAttempts,
        receivedPayload,
      })

      if (attempt < maxAttempts && shouldRetry(appErr, { attempt, maxAttempts, receivedPayload })) {
        continue
      }
      throw appErr
    }
  }

  throw lastError || new AppError(ErrorCodes.UNKNOWN_ERROR, '流式请求失败')
}
