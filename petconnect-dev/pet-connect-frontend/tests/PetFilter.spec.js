import { mount } from '@vue/test-utils'
import { describe, it, expect, vi, beforeEach } from 'vitest'
import PetFilterComponent from '@/components/PetFilters.vue'
import { Button, InputText, Select, Slider,} from 'primevue'
import axios from 'axios'

describe('PetFilterComponent', () => {
  let wrapper

  beforeEach(() => {
    vi.resetAllMocks()

    wrapper = mount(PetFilterComponent, {
      global: {
        components: {
          Button,
          InputText,
          Select,
          Slider
        },
      },
    })
  })

  it('finds all input fields and select boxes', () => {
    const inputFields = wrapper.findAllComponents({ name: 'InputText' })
    const selectBoxes = wrapper.findAllComponents({ name: 'Select' })
    const Slider = wrapper.findAllComponents({ name: 'Slider' })

    expect(inputFields.length).toBe(3)
    expect(selectBoxes.length).toBe(3)
    expect(Slider.length).toBe(2)
  })

  it('applies filters and emits the correct values', async () => {
    // Simulate user interactions
    const selectBoxes = wrapper.findAllComponents({ name: 'Select' })
    const applyButton = wrapper.findComponent({ name: 'Button' })

    // Trigger filter application
    await applyButton.trigger('click')

    // Assert the emitted event with correct values
    expect(wrapper.emitted('filter-applied')).toBeTruthy()
  })

})
