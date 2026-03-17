import axios from 'axios'

import { useUserStore } from '@/stores/user.js'
import { API_BASE_URL } from '@/js/http/baseUrl.js'
import { ErrorCodes, normalizeAxiosError } from '@/js/http/httpError.js'

const api = axios.create({
  baseURL: API_BASE_URL,
  withCredentials: true,
  timeout: 10000,
})

function toAbsoluteMediaUrl(value) {
  if (typeof value !== 'string') return value
  if (!value.startsWith('/media/')) return value

  try {
    return new URL(value, API_BASE_URL).href
  } catch {
    return value
  }
}

function normalizeMediaUrls(payload) {
  if (Array.isArray(payload)) {
    for (let i = 0; i < payload.length; i += 1) {
      payload[i] = normalizeMediaUrls(payload[i])
    }
    return payload
  }

  if (payload && typeof payload === 'object') {
    Object.keys(payload).forEach(key => {
      payload[key] = normalizeMediaUrls(payload[key])
    })
    return payload
  }

  return toAbsoluteMediaUrl(payload)
}

api.interceptors.request.use(config => {
  const user = useUserStore()
  if (user.accessToken) {
    config.headers.Authorization = `Bearer ${user.accessToken}`
  }
  return config
})

let isRefreshing = false
let refreshSubscribers = []

function subscribeTokenRefresh(callback) {
  refreshSubscribers.push(callback)
}

function onRefreshed(token) {
  refreshSubscribers.forEach(cb => cb(token, null))
  refreshSubscribers = []
}

function onRefreshFailed(error) {
  refreshSubscribers.forEach(cb => cb(null, error))
  refreshSubscribers = []
}

function isRefreshRequest(config) {
  return config?.url?.includes('/api/user/account/refresh_token/')
}

api.interceptors.response.use(
  response => {
    if (response?.data) {
      normalizeMediaUrls(response.data)
    }
    return response
  },
  async error => {
    const user = useUserStore()
    const originalRequest = error?.config

    if (!originalRequest) {
      return Promise.reject(normalizeAxiosError(error))
    }

    if (
      error?.response?.status === 401
      && !originalRequest._retry
      && !isRefreshRequest(originalRequest)
    ) {
      originalRequest._retry = true

      return new Promise((resolve, reject) => {
        subscribeTokenRefresh((token, refreshErr) => {
          if (refreshErr || !token) {
            reject(refreshErr || normalizeAxiosError(error))
            return
          }

          originalRequest.headers.Authorization = `Bearer ${token}`
          resolve(api(originalRequest))
        })

        if (!isRefreshing) {
          isRefreshing = true

          axios.post(
            `${API_BASE_URL}/api/user/account/refresh_token/`,
            {},
            { withCredentials: true, timeout: 5000 },
          ).then(res => {
            user.setAccessToken(res.data.access)
            onRefreshed(res.data.access)
          }).catch(refreshRawErr => {
            user.logout()
            const refreshErr = normalizeAxiosError(refreshRawErr)
            onRefreshFailed(refreshErr)

            if (refreshErr.code === ErrorCodes.AUTH_EXPIRED) {
              window.dispatchEvent(new CustomEvent('auth:expired'))
            }
          }).finally(() => {
            isRefreshing = false
          })
        }
      })
    }

    return Promise.reject(normalizeAxiosError(error))
  },
)

export default api
