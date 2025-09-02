import { mount } from '@vue/test-utils'
import { describe, it, expect, vi, beforeEach } from 'vitest'
import UserProfile from '@/components/UserProfile.vue'
import userService from '@/services/userService'
import PrimeVue from 'primevue/config'
import {
  Button,
  Card,
  Column,
  ConfirmationService,
  ConfirmDialog,
  DataTable,
  ToastService,
} from 'primevue'

// Mock the userService
vi.mock('@/services/userService', () => ({
  default: {
    getUserName: vi.fn(),
    getEmail: vi.fn(),
  },
}))

describe('UserProfile.vue', () => {
  let wrapper

  beforeEach(() => {
    userService.getUserName.mockResolvedValue('John Doe')
    userService.getEmail.mockResolvedValue('john.doe@example.com')

    wrapper = mount(UserProfile, {
      global: {
        plugins: [PrimeVue, ToastService, ConfirmationService],
        components: {
          DataTable,
          Card,
          ConfirmDialog,
          Button,
        },
      },
    })
  })

  it('displays the correct username and email', async () => {
    // Mock user data
    const mockUsername = 'TestUser'
    const mockEmail = 'testuser@example.com'

    // Mock the userService methods
    userService.getUserName.mockReturnValue(mockUsername)
    userService.getEmail.mockReturnValue(mockEmail)

    // Mount the component
    const wrapper = mount(UserProfile)

    // Wait for the component to fetch and render data
    await wrapper.vm.$nextTick()

    // Assert username is displayed correctly
    const usernameElement = wrapper.find('.header-center p.font-bold')
    expect(usernameElement.text()).toBe(mockUsername)

    // Assert email is displayed correctly
    const emailElement = wrapper.find('.header-center p.text-gray-400')
    expect(emailElement.text()).toBe(mockEmail)
  })

  it('shows and fills the username and email input fields', async () => {
    // Find the username and email input fields
    const usernameInput = wrapper.find('#username')
    const emailInput = wrapper.find('#email')

    // Ensure the input fields exist
    expect(usernameInput.exists()).toBe(true)
    expect(emailInput.exists()).toBe(true)

    // Fill in the input fields with new values
    await usernameInput.setValue('NewUsername')
    await emailInput.setValue('newemail@example.com')

    // Assert that the input values have been updated
    expect(usernameInput.element.value).toBe('NewUsername')
    expect(emailInput.element.value).toBe('newemail@example.com')
  })

  it('shows the save button when edit is clicked', async () => {
    // Ensure the save button is initially not rendered
    expect(wrapper.find('.save-button').exists()).toBe(false)

    // Find and click the Edit button
    const editButton = wrapper.find('.submit-text-color') // Updated selector
    expect(editButton.exists()).toBe(true) // Ensure button exists
    await editButton.trigger('click')

    // Assert that the Save button appears after clicking Edit
    expect(wrapper.find('.save-button').exists()).toBe(true)
  })
})
