import { describe, it, expect, beforeEach } from 'vitest';
import { mount } from '@vue/test-utils';
import ShelterRegistrationView from '@/views/ShelterRegistrationView.vue';
// Adjust path if needed.
// If you placed it in `views` or `components`, adapt accordingly.
import PrimeVue from 'primevue/config';
import Card from 'primevue/card';
import Button from 'primevue/button';
import InputText from 'primevue/inputtext';
import Password from 'primevue/password';
import InputMask from 'primevue/inputmask';
import Textarea from 'primevue/textarea';

// Mock child components if needed. If the real components are accessible, no need to mock.
// If you need to mock ShelterForm and ShelterLoginForm, you can do so, but here we'll just rely on the real components.

describe('ShelterRegistrationView.vue', () => {
  let wrapper;

  beforeEach(() => {
    wrapper = mount(ShelterRegistrationView, {
      global: {
        plugins: [PrimeVue],
        components: { Card, Button, InputText, Password, InputMask, Textarea }
      },
    });
  });

  it('initially shows "Register as a Shelter" and register form', () => {
    const headerText = wrapper.find('.custom-header span');
    expect(headerText.exists()).toBe(true);
    expect(headerText.text()).toBe('Register as a Shelter');

    // Check that ShelterForm inputs are visible
    const registerButton = wrapper.find('button[type="submit"]');
    expect(registerButton.exists()).toBe(true);
    expect(registerButton.text()).toBe('Register');

    // Check toggle button to login
    const toggleButton = wrapper.find('button.p-button-link');
    expect(toggleButton.exists()).toBe(true);
    expect(toggleButton.text()).toBe('Login as shelter');
  });

  it('switches to login form when "Login as shelter" is clicked', async () => {
    const toggleButton = wrapper.find('button.p-button-link');
    await toggleButton.trigger('click');
    await wrapper.vm.$nextTick();

    const headerText = wrapper.find('.custom-header span');
    expect(headerText.text()).toBe('Login as a Shelter');

    // Check that login form is visible
    const loginButton = wrapper.find('button[type="submit"]');
    expect(loginButton.exists()).toBe(true);
    expect(loginButton.text()).toBe('Login');

    // Check toggle button to register
    const backButton = wrapper.find('button.p-button-link');
    expect(backButton.exists()).toBe(true);
    expect(backButton.text()).toBe('Back to register');
  });

  it('switches back to register form when "Back to register" is clicked', async () => {
    // First, switch to login form
    const toggleButton = wrapper.find('button.p-button-link');
    await toggleButton.trigger('click');
    await wrapper.vm.$nextTick();

    // Now switch back
    const backButton = wrapper.find('button.p-button-link');
    await backButton.trigger('click');
    await wrapper.vm.$nextTick();

    const headerText = wrapper.find('.custom-header span');
    expect(headerText.text()).toBe('Register as a Shelter');
  });
});
