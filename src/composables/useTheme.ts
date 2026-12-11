import { onBeforeUnmount, onMounted, ref } from 'vue'

export function useTheme() {
  const isDark = ref(false)
  let mediaQuery: MediaQueryList | null = null

  function applyTheme(dark: boolean) {
    isDark.value = dark
    document.documentElement.classList.toggle('dark', dark)
    const meta = document.querySelector('meta[name="theme-color"]')
    if (meta) meta.setAttribute('content', dark ? '#1c1917' : '#ffffff')
  }

  function handleSystemChange(e: MediaQueryListEvent) {
    applyTheme(e.matches)
  }

  onMounted(() => {
    mediaQuery = window.matchMedia('(prefers-color-scheme: dark)')
    applyTheme(mediaQuery.matches)
    mediaQuery.addEventListener('change', handleSystemChange)
  })

  onBeforeUnmount(() => {
    mediaQuery?.removeEventListener('change', handleSystemChange)
  })

  function toggleTheme() {
    applyTheme(!isDark.value)
  }

  return { isDark, toggleTheme }
}
