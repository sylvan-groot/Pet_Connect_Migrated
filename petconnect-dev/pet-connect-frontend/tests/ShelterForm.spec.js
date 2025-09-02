import { describe, it, expect, beforeEach } from 'vitest';
import { mount } from '@vue/test-utils';
import ShelterForm from '@/components/ShelterForm.vue';
import PrimeVue from 'primevue/config';
import { InputText, InputMask, Textarea, Password, Button } from 'primevue';

describe('ShelterForm.vue', () => {
  let wrapper;

  beforeEach(() => {
    wrapper = mount(ShelterForm, {
      global: {
        plugins: [PrimeVue],
        components: { InputText, InputMask, Textarea, Password, Button },
      },
    });
  });

  it('renders all input fields and the register button', () => {
    const nameInput = wrapper.find('input[placeholder="Shelter Name"]');
    expect(nameInput.exists()).toBe(true);

    const emailInput = wrapper.find('input[placeholder="Email"]');
    expect(emailInput.exists()).toBe(true);

    const passwordInput = wrapper.find('input[placeholder="Password"]');
    expect(passwordInput.exists()).toBe(true);

    const confirmPasswordInput = wrapper.find('input[placeholder="Confirm Password"]');
    expect(confirmPasswordInput.exists()).toBe(true);

    const phoneInput = wrapper.find('input[placeholder="Enter your phone number (Optional)"]');
    expect(phoneInput.exists()).toBe(true);

    const addressInput = wrapper.find('input[placeholder="Address"]');
    expect(addressInput.exists()).toBe(true);

    const descriptionTextarea = wrapper.find('textarea[placeholder="Description"]');
    expect(descriptionTextarea.exists()).toBe(true);

    const websiteInput = wrapper.find('input[placeholder="Website"]');
    expect(websiteInput.exists()).toBe(true);

    const profilePictureInput = wrapper.find('input[placeholder="Profile Picture URL"]');
    expect(profilePictureInput.exists()).toBe(true);

    const registerButton = wrapper.find('button[type="submit"]');
    expect(registerButton.exists()).toBe(true);
  });
});
