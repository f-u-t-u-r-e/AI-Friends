export const ErrorCodes = {
  NETWORK_TIMEOUT: 'NETWORK_TIMEOUT',
  NETWORK_ERROR: 'NETWORK_ERROR',
  REQUEST_ABORTED: 'REQUEST_ABORTED',
  AUTH_EXPIRED: 'AUTH_EXPIRED',
  SERVER_ERROR: 'SERVER_ERROR',
  UPSTREAM_ERROR: 'UPSTREAM_ERROR',
  UNKNOWN_ERROR: 'UNKNOWN_ERROR',
}

export class AppError extends Error {
  constructor(code, message, options = {}) {
    super(message)
    this.name = 'AppError'
    this.code = code
    this.status = options.status ?? null
    this.requestId = options.requestId ?? null
    this.backendCode = options.backendCode ?? null
    this.cause = options.cause
  }
}

export function isAppError(error) {
  return error instanceof AppError
}

function isUpstreamCode(code) {
  return [
    'UPSTREAM_ERROR',
    'UPSTREAM_INIT_FAILED',
    'CHAT_STREAM_ERROR',
  ].includes(code)
}

export function mapHttpErrorCode(status, backendCode) {
  if (status === 401) return ErrorCodes.AUTH_EXPIRED
  if (isUpstreamCode(backendCode)) return ErrorCodes.UPSTREAM_ERROR
  if (status >= 500) return ErrorCodes.SERVER_ERROR
  return ErrorCodes.UNKNOWN_ERROR
}

export function normalizeAxiosError(error) {
  if (isAppError(error)) return error

  const response = error?.response
  if (!response) {
    if (error?.code === 'ECONNABORTED') {
      return new AppError(ErrorCodes.NETWORK_TIMEOUT, '请求超时，请稍后重试', {
        cause: error,
      })
    }

    return new AppError(ErrorCodes.NETWORK_ERROR, '网络异常，请检查连接后重试', {
      cause: error,
    })
  }

  const data = response.data || {}
  const backendCode = data.error_code || null
  const code = mapHttpErrorCode(response.status, backendCode)
  const message = data.message || data.result || `请求失败(${response.status})`

  return new AppError(code, message, {
    status: response.status,
    requestId: data.request_id || null,
    backendCode,
    cause: error,
  })
}

export function toUserMessage(error, fallback = '请求失败，请稍后重试') {
  if (isAppError(error)) return error.message || fallback
  return fallback
}
