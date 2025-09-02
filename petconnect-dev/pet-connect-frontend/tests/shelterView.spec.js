import { mount } from '@vue/test-utils'
import { describe, it, expect, beforeEach, vi } from 'vitest'
import axios from 'axios'
import ShelterView from '@/views/ShelterView.vue'
import ProgressSpinner from 'primevue/progressspinner'
import Fieldset from 'primevue/fieldset'
import Image from 'primevue/image'
import Button from 'primevue/button'
import PetCarousel from '@/components/homepage/PetCarousel.vue'
import PrimeVue from 'primevue/config'
import { ConfirmationService, ConfirmDialog, ToastService } from 'primevue'
import ShelterEmployeeOverview from '@/components/shelter/ShelterEmployeeOverview.vue'
import ShelterChatManage from '@/components/shelter/ShelterChatManage.vue'

// Mock axios for API requests
vi.mock('axios')

describe('ShelterView.vue', () => {
  let wrapper
  const mockShelterData = {
    center_id: 1,
    name: 'Happy Tails Center',
    email: 'info@happytails.com',
    phone_number: '555-1234',
    address: '123 Main St, Springfield',
    website: 'https://happytails.com',
    profile_picture: '/src/assets/images/center.png',
    description: 'A shelter that cares for all animals.',
    created_at: '2020-01-01T00:00:00Z',
    owner:1,
    unique_code: '12345678',
  }

  const mockShelterPets = [
    {
      name: 'Buddy',
      images: [
        {
          "id": 5,
          "image_url": "/src/assets/images/center.png"
        }
      ],
      species: 'Dog',
      breed: 'Golden Retriever',
      age: 3,
      gender: 'Male',
      size: 'Large',
      color: 'Golden',
      adoption_status: 'Available',
      description: 'Buddy is a loyal and playful Golden Retriever.',
      photo_url: '/src/assets/images/dog.jpg',
    },
  ]

  beforeEach(async () => {
    vi.resetAllMocks()

    axios.get.mockImplementation((url) => {
      if (url === `/api/shelters/1`) {
        return Promise.resolve({ data: mockShelterData, status: 200 })
      } else if (url === `/api/shelters/1/animals`) {
        return Promise.resolve({ data: mockShelterPets, status: 200 })
      } else if (url === `/api/shelters/1/code`) {
        return Promise.resolve({ data: 'testcode', status: 200 })
      } else {
        return Promise.reject(new Error(url + ' Not Found'))
      }
    })

    wrapper = mount(ShelterView, {
      global: {
        components: { ProgressSpinner, Fieldset, Image, Button, PetCarousel, ConfirmDialog,ShelterChatManage,ShelterEmployeeOverview },
        plugins: [PrimeVue, ToastService, ConfirmationService],
      },
    })

    await wrapper.vm.$nextTick()
    await wrapper.vm.$nextTick()
    await wrapper.vm.$nextTick()
    await wrapper.vm.$nextTick()
    // Wait for all different requests and sub component requests to finish
  })

  it('fetches and displays shelter data correctly', async () => {
    expect(wrapper.text()).toContain(mockShelterData.name)
    expect(wrapper.text()).toContain(mockShelterData.address)
    expect(wrapper.text()).toContain(mockShelterData.phone_number)
    expect(wrapper.text()).toContain(mockShelterData.email)
    expect(wrapper.text()).toContain(mockShelterData.website)
    expect(wrapper.text()).toContain(mockShelterData.description)
  })

  it('renders the shelter profile picture with correct attributes', async () => {
    const profileImage = wrapper.find('img')
    expect(profileImage.exists()).toBe(true)
    expect(profileImage.attributes('src')).toBe(mockShelterData.profile_picture)
  })

  it('fetches and displays shelter pets correctly', async () => {
    expect(wrapper.text()).toContain(mockShelterPets[0].name)
    expect(wrapper.text()).toContain(mockShelterPets[0].size)
  })
})
