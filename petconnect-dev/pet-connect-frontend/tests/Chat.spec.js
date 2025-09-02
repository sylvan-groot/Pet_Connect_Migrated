import { mount } from '@vue/test-utils'
import { describe, it, expect, beforeEach, vi } from 'vitest'
import userService from '@/services/userService.js'
import chatService from '@/services/chatService.js'
import ChatDialogue from '@/components/chat/ChatDialogue.vue'
import { Badge, Button, Panel } from 'primevue'
import Message from 'primevue/message'

vi.mock('@/services/chatService.js')
vi.mock('@/services/userService.js')

describe('HomeView', () => {
  let wrapper

  beforeEach(() => {
    window.matchMedia = vi.fn().mockImplementation((query) => ({
      matches: false,
    }))

    chatService.currentChat = {
      value: {
        receiver: 'Test Receiver',
        messages: [
          { user: '1', message: 'Hello', created: '2023-01-01T00:00:00Z' },
          { user: '2', message: 'Hi', created: '2023-01-01T00:01:00Z' },
        ],
      },
    }
    userService.getUserId.mockReturnValue('1')

    wrapper = mount(ChatDialogue, {
      global: {
        components: {
          Panel, Message, Button, Badge
        },
      },
    })
  })
  it('renders chat messages', () => {
    const messages = wrapper.findAll('#msg')
    expect(messages.length).toBe(2)
    expect(messages.at(0).text()).toContain('Hello')
    expect(messages.at(1).text()).toContain('Hi')
  })

  it('sends a message', async () => {
    const input = wrapper.find('input')
    await input.setValue('New message')
    await wrapper.find('button').trigger('click')

    expect(chatService.sendMessage).toHaveBeenCalledWith('New message')
  })

  it('toggles minimize state', async () => {
    const minimizeButton = wrapper.find('.pi-sort-down-fill')
    await minimizeButton.trigger('click')

    expect(wrapper.vm.minimized).toBe(true)
  })

  it('closes the chat', async () => {
    const closeButton = wrapper.find('.pi-times')
    await closeButton.trigger('click')

    expect(chatService.closeChat).toHaveBeenCalled()
  })

  it('Shows badge when new message is received on minimized chat', async () => {
    wrapper.vm.minimized = true
    await wrapper.vm.$nextTick()
    chatService.currentChat.value.messages.push(
      { user: '1', message: 'Hello', created: '2023-01-01T00:00:00Z' })
    await wrapper.vm.$nextTick()
    window.dispatchEvent(new CustomEvent('message-added'))
    await wrapper.vm.$nextTick()

    const badge = wrapper.findComponent(Badge)
    expect(badge.exists()).toBe(true)
  })
})
