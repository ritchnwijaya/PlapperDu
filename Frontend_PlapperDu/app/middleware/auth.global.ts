// middleware/auth.global.ts
export default defineNuxtRouteMiddleware((to) => {
  const { token } = useAuth()
  const localePath = useLocalePath()

  // Generate the localized versions of your public pages
  const publicPages = [
    localePath('/login'), 
    localePath('/signup'), 
    localePath('/password/request'), 
    localePath('/password/reset'),
    localePath('/verify')
  ]

  // Check if the destination path is in our localized public list
  if (publicPages.includes(to.path)) {
    return
  }

  if (!token.value) {
    // Also use localePath here so they go to the right language login page!
    return navigateTo(localePath('/login'))
  }
})