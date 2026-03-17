import defaultUserAvatar from '@/assets/default-user-avatar.svg'

export const DEFAULT_USER_AVATAR = defaultUserAvatar

export function getUserAvatar(photo) {
  return photo || DEFAULT_USER_AVATAR
}

export function onUserAvatarError(event) {
  const target = event?.target
  if (!(target instanceof HTMLImageElement)) return
  if (target.dataset.defaultAvatarApplied === '1') return

  target.dataset.defaultAvatarApplied = '1'
  target.src = DEFAULT_USER_AVATAR
}
