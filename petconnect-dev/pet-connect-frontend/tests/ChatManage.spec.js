import { mount } from '@vue/test-utils'
import { describe, it, expect, beforeEach, vi } from 'vitest'
import chatService from '@/services/chatService.js'
import ShelterChatManage from '@/components/shelter/ShelterChatManage.vue'
import { Button, Card, Column, ConfirmationService, ConfirmDialog, DataTable, ToastService } from 'primevue'
import shelterService from '@/services/shelterService.js'
import PrimeVue from 'primevue/config'

vi.mock('@/services/chatService.js')
vi.mock('@/services/shelterService.js')


describe('ShelterChatManage.vue', () => {
  let wrapper


  beforeEach(() => {
    chatService.getAllChatsFromShelter.mockResolvedValue([
      {
        id: 1,
        username: 'User1',
        created: '2023-01-01T00:00:00Z',
        last_updated: '2023-01-01T01:00:00Z',
        last_message_sender: 'User1',
      },
    ])
    shelterService.isEmployee.mockResolvedValue({ is_employee: true })
    wrapper = mount(ShelterChatManage, {
      global: {
        plugins: [PrimeVue, ToastService, ConfirmationService],
        components: {
          DataTable, Column, Card, ConfirmDialog, Button
        },
      },
    })
  })

  it('renders no active chats message when there are no conversations', async () => {
    chatService.getAllChatsFromShelter.mockResolvedValue([])
    await wrapper.vm.loadConversations()
    expect(wrapper.text()).toContain('No active chats')
  })

  it('renders conversations when there are active chats', async () => {
    await wrapper.vm.loadConversations()
    expect(wrapper.findAllComponents(DataTable).length).toBe(1)
    expect(wrapper.text()).toContain('User1')
  })

})
