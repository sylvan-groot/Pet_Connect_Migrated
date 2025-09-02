import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import PetDetail from '../views/PetDetail.vue'
import Login from '../components/Login.vue'
import Register from '../components/Register.vue'
import Profile from '../components/UserProfile.vue'
import SheltersOverview from '../components/SheltersOverview.vue'
import ShelterView from '@/views/ShelterView.vue'
import RegisterShelterView from '../views/ShelterRegistrationView.vue'
import EndUserShelterOverview from '../components/EndUserShelterOverview.vue'
import AnimalOverview from '@/views/AnimalOverview.vue'
import JoinShelterView from '@/views/JoinShelterView.vue'
import About from '../components/About.vue'
import Contact from '../components/Contact.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },
    {
      path: '/pet-details/:pet_id',
      component: PetDetail,
      props: true,
    },
    {
      path: '/login',
      name: 'login',
      component: Login,
    },
    {
      path: '/register',
      name: 'register',
      component: Register,
    },
    {
      path: '/profile',
      name: 'profile',
      component: Profile,
      meta: { requiresAuth: true },
    },
    {
      path: '/shelter/:id',
      name: 'shelter',
      component: ShelterView,
    },
    {
      path: '/animals',
      name: 'animals',
      component: AnimalOverview,
    },
    {
      path: '/shelter/join/:code',
      name: 'join',
      component: JoinShelterView,
    },
    {
      path: '/endUser-shelters',
      name: 'shelters',
      component: EndUserShelterOverview,
    },
  ],
})

router.beforeEach((to, from, next) => {
  const isLoggedIn = localStorage.getItem('accessToken') !== null

  if (to.meta.requiresAuth && !isLoggedIn) {
    next('/login')
  } else {
    next()
  }
})

export default router
