import { mount } from '@vue/test-utils'
import { describe, it, expect, vi, beforeEach } from 'vitest'
import PetFormComponent from '@/components/PetForm.vue'
import { Button, InputText, Select, Textarea } from 'primevue'
import axios from 'axios'

describe('PetFormComponent', () => {
  let wrapper

  beforeEach(() => {
    vi.resetAllMocks()

    wrapper = mount(PetFormComponent, {
      props: {
        shelterId: '123',
      },
      global: {
        components: {
          Button,
          InputText,
          Select,
          Textarea,
        },
      },
    })
  })

  it('uploads images and includes them in the request', async () => {
    const mockPost = vi.spyOn(axios, 'post').mockResolvedValue({ data: {} });
  
    // Mock the DataTransfer object
    class MockDataTransfer {
      constructor() {
        this.items = [];
      }
  
      get files() {
        return this.items.map((item) => item.file);
      }
  
      add(file) {
        this.items.push({ file });
      }
    }
  
    // Create a mock file
    const file = new File(['dummy content'], 'dog.jpg', { type: 'image/jpeg' });
  
    // Mock the file input
    const fileInput = wrapper.find('input[type="file"]');
    const dataTransfer = new MockDataTransfer();
    dataTransfer.add(file);
  
    // Set the files property
    Object.defineProperty(fileInput.element, 'files', {
      value: dataTransfer.files,
      writable: false,
    });
  
    // Trigger the change event to simulate file selection
    await fileInput.trigger('change');
  
    // Fill the rest of the form
    const inputFields = wrapper.findAllComponents({ name: 'InputText' });
    await inputFields[0].setValue('Buddy'); // Name
    await inputFields[1].setValue('Dog');  // Species
    await inputFields[2].setValue('Labrador'); // Breed
    await inputFields[3].setValue(3); // Age
    await inputFields[4].setValue('Yellow'); // Color
    await inputFields[5].setValue(30); // Weight
  
    const selectBoxes = wrapper.findAllComponents({ name: 'Select' });
    await selectBoxes[0].vm.$emit('update:modelValue', 'Male'); // Gender
    await selectBoxes[1].vm.$emit('update:modelValue', 'Medium'); // Size
    await selectBoxes[2].vm.$emit('update:modelValue', 'Available'); // Adoption Status
  
    // Submit the form
    await wrapper.find('form').trigger('submit.prevent');
  
    // Check if the mock post request was called with the FormData
    expect(mockPost).toHaveBeenCalledWith('/api/pets/', expect.any(FormData), {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  
    // Ensure the image file is included in the FormData
    const formData = mockPost.mock.calls[0][1];
    expect(formData.getAll('images')).toContain(file);
  });

  it('updates a pet with new data and images', async () => {
    // Set the component in edit mode with initial data
    await wrapper.setProps({
      pet: {
        pet_id: '123',
        name: 'Buddy',
        species: 'Dog',
        breed: 'Golden Retriever',
        age: 4,
        gender: 'Male',
        size: 'Large',
        color: 'Golden',
        adoption_status: 'Available',
        description: 'Friendly and playful',
        compatibility: 'Good with kids',
        health: 'Healthy',
        personality: 'Energetic',
        weight: 30,
      },
    });
  
    const mockPut = vi.spyOn(axios, 'put').mockResolvedValue({ data: {} });
  
    // Update some fields
    const inputFields = wrapper.findAllComponents({ name: 'InputText' });
    await inputFields[0].setValue('Max'); // Name
    await inputFields[3].setValue(5); // Age
  
    // Mock the DataTransfer object
    class MockDataTransfer {
      constructor() {
        this.items = [];
      }
  
      get files() {
        return this.items.map((item) => item.file);
      }
  
      add(file) {
        this.items.push({ file });
      }
    }
  
    // Create a mock file
    const file = new File(['updated content'], 'updated_dog.jpg', { type: 'image/jpeg' });
  
    // Mock the file input
    const fileInput = wrapper.find('input[type="file"]');
    const dataTransfer = new MockDataTransfer();
    dataTransfer.add(file);
  
    // Set the files property
    Object.defineProperty(fileInput.element, 'files', {
      value: dataTransfer.files,
      writable: false,
    });
  
    // Trigger the change event to simulate file selection
    await fileInput.trigger('change');
  
    // Submit the form
    await wrapper.find('form').trigger('submit.prevent');
  
    // Check if the mock put request was called with updated data
    expect(mockPut).toHaveBeenCalledWith(
      '/api/pets/123/edit/',
      expect.any(FormData),
      {
        headers: { 'Content-Type': 'multipart/form-data' },
      }
    );
  
    // Ensure the updated image file is included in the FormData
    const formData = mockPut.mock.calls[0][1];
    expect(formData.getAll('images')).toContain(file); // Ensure the file is in the 'images'
    expect(formData.get('name')).toBe('Max'); // Check name field
    expect(formData.get('age')).toBe('5'); // Check age field
  });

  it('finds all input fields, select boxes, and textareas', () => {
    const inputFields = wrapper.findAllComponents({ name: 'InputText' })
    const selectBoxes = wrapper.findAllComponents({ name: 'Select' })
    const textAreas = wrapper.findAllComponents({ name: 'Textarea' })

    expect(textAreas.length).toBe(4)
    expect(inputFields.length).toBe(6) // Matches the number of InputText components
    expect(selectBoxes.length).toBe(3) // Matches the number of Select components
  })

  it('mocks the submit button using axios', async () => {
    const mockPost = vi.spyOn(axios, 'post').mockResolvedValue({ data: {} })

    // Fill form to simulate valid submission
    await wrapper.findAllComponents({ name: 'InputText' })[0].setValue('Buddy')
    await wrapper.findAllComponents({ name: 'Select' })[0].setValue('Male')
    await wrapper.findAllComponents({ name: 'Select' })[1].setValue('Small')
    await wrapper.findAllComponents({ name: 'Select' })[2].setValue('Available')

    // Simulate form submission
    await wrapper.find('form').trigger('submit.prevent')

    expect(mockPost).toHaveBeenCalledWith('/api/pets/', expect.any(FormData), {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  })
})
