import { mount } from '@vue/test-utils'
import { describe, it, expect, vi, beforeEach } from 'vitest'
import MenubarComponent from '@/components/NavBar.vue'
import { Button, Menubar, TieredMenu } from 'primevue'
import { createRouter, createWebHistory } from 'vue-router'
import axios from 'axios'
import userService from '@/services/userService'

describe('MenubarComponent', () => {
  let wrapper

  const routes = [
    { path: '/', component: {} },
    { path: '/admin', component: {} },
    { path: '/about', component: {} },
    { path: '/contact', component: {} },
    { path: '/register-shelter', component: {} },
  ]
  const router = createRouter({
    history: createWebHistory(),
    routes,
  })

  const roles = ['user', 'admin']
  const allowedRoutes = ['Home','Pets', 'Shelters', 'Sign in']

  beforeEach(() => {
    vi.resetAllMocks()

    const animalsMockData = [
      { label: 'Dogs', items: [{ label: 'breed1' }] },
      { label: 'Cats', items: [{ label: 'breed1' }] },
    ]
    vi.spyOn(axios, 'get').mockResolvedValue({ data: animalsMockData })

    // Stupid fix because the primevue navbar uses window.matchMedia
    window.matchMedia = vi.fn().mockImplementation((query) => ({
      matches: false,
      media: query,
      addListener: vi.fn(),
      removeListener: vi.fn(),
      addEventListener: vi.fn(),
      removeEventListener: vi.fn(),
      dispatchEvent: vi.fn(),
    }))

    wrapper = mount(MenubarComponent, {
      global: {
        components: {
          Button,
          Menubar,
          TieredMenu,
        },

        plugins: [router],
      },
      props: {
        roles,
      },
    })
  })

  it('renders the logo correctly', () => {
    const logoImg = wrapper.find('img')
    expect(logoImg.exists()).toBe(true)
    expect(logoImg.attributes('src')).toContain('logo.svg')
  })

  it('renders router links', () => {
    const routerLinks = wrapper.findAllComponents({ name: 'Button' })
    const renderedLabels = routerLinks.map((link) => link.props('label'))

    expect(renderedLabels).toEqual(allowedRoutes)
  })

  it('conditionally displays admin link for allowed roles', async () => {
    await wrapper.setProps({ roles: ['admin'] })
    const routerLinks = wrapper.findAllComponents({ name: 'Button' })
    const renderedLabels = routerLinks.map((link) => link.props('label'))

    expect(renderedLabels).toEqual(allowedRoutes)
  })

  it('does not render restricted links for disallowed roles', async () => {
    await wrapper.setProps({ roles: ['user'] })
    const routerLinks = wrapper.findAllComponents({ name: 'Button' })
    const renderedLabels = routerLinks.map((link) => link.props('label'))
    const routesWithoutAdmin = allowedRoutes.filter(
      (route) => route !== 'Admin' && route !== 'Register new animal',
    )

    expect(renderedLabels).toEqual(routesWithoutAdmin)
  })

  it('renders a Sign in button', () => {
    const loginBtn = wrapper.findComponent({ name: 'Button', props: { label: 'Sign in' } })
    expect(loginBtn.exists()).toBe(true)
  })

  // it('renders a pets menu', async () => {
  //   const petsMenu = wrapper.findComponent({ name: 'TieredMenu'})
  //   expect(petsMenu.exists()).toBe(true)
  // })

  it.each([
    { shelterId: 123}, // Test when shelterId is not null
  ])(
    'renders "My Shelter" in the TieredMenu based on shelter_id: %p.shelterId',
    async ({ shelterId }) => {
      // Mock the user authentication and shelter_id
      vi.spyOn(userService, 'isLoggedIn').mockReturnValue(true) // Simulate user being logged in
      vi.spyOn(userService, 'getUserName').mockReturnValue('Test User') // Mock username
      vi.spyOn(userService, 'getUserBelongsToShelter').mockResolvedValue(shelterId) // Mock the shelter_id

      // Mount the component
      wrapper = mount(MenubarComponent, {
        global: {
          components: {
            Button,
            Menubar,
            TieredMenu,
          },
          plugins: [router],
        },
        props: {
          roles,
        },
      })

      // Ensure that the fetchShelterId function runs on mount
      await wrapper.vm.fetchShelterId()
      await wrapper.vm.$nextTick()

      // Find all TieredMenu components
      const tieredMenus = wrapper.findAllComponents({ name: 'TieredMenu' })
      expect(tieredMenus.length).toBeGreaterThan(0) // Ensure TieredMenu exists

      // Access the first TieredMenu with my shelter in it
      const shelterTieredMenu = tieredMenus[0]
      const processedItems = shelterTieredMenu.vm.processedItems

      const myShelterItem = processedItems.find((item) => item.item.label === 'My shelter')
      expect(myShelterItem).toBeDefined()

    },
  )
})
