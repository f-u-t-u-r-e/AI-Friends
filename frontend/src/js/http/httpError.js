export const ErrorCodes = {
  NETWORK_TIMEOUT: 'NETWORK_TIMEOUT',
  NETWORK_ERROR: 'NETWORK_ERROR',
  REQUEST_ABORTED: 'REQUEST_ABORTED',
  AUTH_EXPIRED: 'AUTH_EXPIRED',
  VALIDATION_ERROR: 'VALIDATION_ERROR',
  CONFLICT: 'CONFLICT',
  NOT_FOUND: 'NOT_FOUND',
  PERMISSION_DENIED: 'PERMISSION_DENIED',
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
  if (backendCode === 'AUTH_EXPIRED' || backendCode === 'AUTH_REQUIRED') {
    return ErrorCodes.AUTH_EXPIRED
  }
  if (backendCode === 'PERMISSION_DENIED') return ErrorCodes.PERMISSION_DENIED
  if (backendCode === 'USERNAME_EXISTS') return ErrorCodes.CONFLICT
  if (
    backendCode === 'CHARACTER_NOT_FOUND'
    || backendCode === 'FRIEND_NOT_FOUND'
    || backendCode === 'USER_PROFILE_NOT_FOUND'
    || backendCode === 'NOT_FOUND'
  ) {
    return ErrorCodes.NOT_FOUND
  }
  if (
    backendCode === 'INVALID_PARAMS'
    || backendCode === 'EMPTY_MESSAGE'
    || backendCode === 'INVALID_CREDENTIALS'
    || backendCode === 'MISSING_PHOTO'
    || backendCode === 'MISSING_BACKGROUND_IMAGE'
  ) {
    return ErrorCodes.VALIDATION_ERROR
  }
  if (isUpstreamCode(backendCode)) return ErrorCodes.UPSTREAM_ERROR
  if (status === 401) return ErrorCodes.AUTH_EXPIRED
  if (status === 403) return ErrorCodes.PERMISSION_DENIED
  if (status === 404) return ErrorCodes.NOT_FOUND
  if (status === 409) return ErrorCodes.CONFLICT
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
