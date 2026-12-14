import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

import LoginView from '@/pages/LoginView.vue'
import DashboardView from '@/pages/DashboardView.vue'
import TrackingView from '@/pages/colis/TrackingView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),

  routes: [
    {
      path: '/login',
      name: 'login',
      component: LoginView,
      meta: { guest: true },
    },
    {
      path: '/',
      name: 'dashboard',
      component: DashboardView,
      meta: {
        requiresAuth: true,
        roles: ['ADMIN', 'MANAGER', 'RELAY_MANAGER'],
      },
    },
    {
      path: '/suivi',
      name: 'tracking',
      component: TrackingView,
      meta: {
        requiresAuth: true,
        roles: ['ADMIN', 'MANAGER', 'RELAY_MANAGER', 'CLIENT'],
      },
    },
  ],
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()

  await auth.initialize()

  if (to.meta.requiresAuth && !auth.isAuthenticated()) {
    return '/login'
  }

  if (to.meta.guest && auth.isAuthenticated()) {
    return '/'
  }

  const roles = to.meta.roles as string[] | undefined

  if (roles && auth.user && !roles.includes(auth.user.role)) {
    return '/suivi'
  }
})

export default router
