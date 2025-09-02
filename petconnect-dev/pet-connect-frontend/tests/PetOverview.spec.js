import { mount } from '@vue/test-utils'
import { describe, it, expect, vi, beforeEach } from 'vitest'
import PetsOverview from '@/components/homepage/PetsOverview.vue'
import PetCarousel from '@/components/homepage/PetCarousel.vue'
import axios from 'axios'

describe('PetsOverview', () => {
  let wrapper
  const mockData = [
    {
      "name": "Dog",
      "items": [
        {
          "name": "Labrador",
          "images": [
            "https://i.imgur.com/UZFOMzL.jpeg",
          ]
        }
      ]
    },
    {
      "name": "Cat",
      "items": [
        {
          "name": "idk",
          "images": [
            "https://i.imgur.com/UZFOMzL.jpeg"
          ]
        }
      ]
    }
  ]
  beforeEach(() => {
    vi.resetAllMocks()

    vi.spyOn(axios, 'get').mockResolvedValue({ data: mockData })


    wrapper = mount(PetsOverview, {
      props: {
        searchData: null,
      },
      global: {
        components: {
          PetCarousel,
        },
      },
    })
  })

  it('renders a message when no animals are registered', async () => {
    await vi.spyOn(axios, 'get').mockResolvedValue({ data: [] })
    // Custom wrapper so we dont have the axios call with mock data from setup.
    wrapper = mount(PetsOverview, {
      props: {
        searchData: null,
      },
      global: {
        components: {
          PetCarousel,
        },
      },
    })

    await wrapper.vm.$nextTick()
    const message = wrapper.find('h1')
    expect(message.exists()).toBe(true)
    expect(message.text()).toBe('No animals registered yet. Come back later')
  })

  it('renders PetCarousel components when animals are available', async () => {
    await wrapper.vm.$nextTick()
    const carousels = wrapper.findAllComponents(PetCarousel)
    expect(carousels.length).toBe(2)
  })

  it('filters animals based on searchData', async () => {
    await wrapper.setProps({ searchData: { species: 'dog' } })
    await wrapper.vm.$nextTick()
    const carousels = wrapper.findAllComponents(PetCarousel)
    expect(carousels.length).toBe(1)
    expect(carousels[0].props('card').name).toBe('Dog')
  })
})
