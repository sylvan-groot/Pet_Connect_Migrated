import { mount } from '@vue/test-utils'
import { describe, it, expect, beforeEach, vi } from 'vitest'
import { Card, ConfirmationService, IconField, ToastService } from 'primevue'
import PrimeVue from 'primevue/config'
import shelterService from '@/services/shelterService.js'
import ShelterJoinCode from '@/components/shelter/ShelterJoinCode.vue'

vi.mock('@/services/shelterService.js')

describe('ShelterManageEmployees.vue', () => {
  let wrapper
  vi.mock('@/services/shelterService.js')

  beforeEach(() => {
    shelterService.getShelterInviteCode.mockResolvedValue({ data: '12345678' })

    wrapper = mount(ShelterJoinCode, {
      global: {
        plugins: [PrimeVue, ToastService, ConfirmationService],
        components: {
          IconField, Card
        },
      },
    })
  })
  it('renders the component', () => {
    expect(wrapper.exists()).toBe(true)
  })

  it('displays the invitation code when inviteUrl is set', async () => {
    expect(wrapper.find('input').element.value).toBe(`${window.location.origin}/shelter/join/12345678`)
  })

  it('copies the invite URL to clipboard', async () => {
    Object.assign(navigator, {
      clipboard: {
        writeText: vi.fn().mockResolvedValue(),
      },
    })
    await wrapper.find('.pi-copy').trigger('click')
    expect(navigator.clipboard.writeText).toHaveBeenCalledWith(`${window.location.origin}/shelter/join/12345678`)
  })

  it('shows a toast message when the invite URL is copied', async () => {
    const toastSpy = vi.spyOn(wrapper.vm.$toast, 'add')
    await wrapper.find('.pi-copy').trigger('click')
    expect(toastSpy).toHaveBeenCalledWith({
      severity: 'success',
      summary: 'Link copied',
      detail: 'Link copied successfully',
      life: 3000,
    })
  })

  it('generates invite URL on mount', async () => {
    shelterService.getShelterInviteCode.mockResolvedValue({ data: '12345678' })
    await wrapper.vm.$nextTick()
    expect(wrapper.vm.inviteUrl).toBe(`${window.location.origin}/shelter/join/12345678`)
  })


})
