import { mount } from '@vue/test-utils'
import { describe, it, expect, beforeEach, vi } from 'vitest'
import HomeView from '@/views/HomeView.vue'
import Card from 'primevue/card'
import HomepageText from '@/components/homepage/HomepageText.vue'
import ShelterService from '@/services/shelterService.js'
import PetService from '@/services/petService.js'

vi.mock('@/services/shelterService.js')
vi.mock('@/services/petService.js')

describe('HomeView', () => {
  let wrapper

  beforeEach(() => {
    ShelterService.getShelterCount.mockResolvedValue({ data: 5 })
    PetService.getPetCount.mockResolvedValue({ data: 10 })

    wrapper = mount(HomeView, {
      global: {
        components: {
          HomepageText,
          Card,
        },
      },
    })
  })

  it('renders correctly', () => {
    expect(wrapper.exists()).toBe(true)
  })

  it('calls fetchShelters and fetchPets on mount', async () => {
    expect(ShelterService.getShelterCount).toHaveBeenCalled()
    expect(PetService.getPetCount).toHaveBeenCalled()
  })

  it('displays the correct number of shelters and pets', async () => {
    await wrapper.vm.$nextTick() // Wait for the next DOM update cycle
    expect(wrapper.html()).toContain('5')
    expect(wrapper.html()).toContain('10')
  })

})
