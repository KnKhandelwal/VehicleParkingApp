import { createRouter, createWebHistory } from 'vue-router';
import store from '../store'; 
import LoginView from '../views/LoginView.vue';
import RegisterView from '../views/RegisterView.vue';
import UserDashboard from '../views/UserDashboard.vue';
import AdminDashboard from '../views/AdminDashboard.vue';

const routes = [
  {
    path: '/',
    name: 'Login',
    component: LoginView,
  },
  {
    path: '/register',
    name: 'Register',
    component: RegisterView,
  },
  {
    path: '/dashboard',
    name: 'UserDashboard',
    component: UserDashboard,
    meta: { requiresAuth: true, role: 'user' } 
  },
  {
    path: '/admin',
    name: 'AdminDashboard',
    component: AdminDashboard,
    meta: { requiresAuth: true, role: 'admin' } 
  },
];

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes,
});

router.beforeEach((to, from, next) => {
  const requiresAuth = to.meta.requiresAuth;
  const expectedRole = to.meta.role;
  const isAuthenticated = store.getters.isAuthenticated;
  const userRole = store.getters.userRole;

  if (requiresAuth && !isAuthenticated) {
    next({ name: 'Login' });
  } 
  else if (requiresAuth && expectedRole && userRole !== expectedRole) {
    next({ name: 'Login' });
  } 
  else {
    next();
  }
});

export default router;