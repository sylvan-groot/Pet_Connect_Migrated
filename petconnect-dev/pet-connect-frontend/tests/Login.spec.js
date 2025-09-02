import { describe, it, expect, vi } from 'vitest';
import { mount } from '@vue/test-utils';
import Login from '@/components/Login.vue';
import PrimeVue from 'primevue/config';
import { InputText, Password, Button } from 'primevue';

describe('Login.vue', () => {
    it('renders email, password input fields, and a submit button', () => {
      const wrapper = mount(Login, {
        global: {
          plugins: [PrimeVue],
          components: {
            InputText,
            Password,
            Button,
          },
        },
      });
  
      // Check if email input exists
      const emailInput = wrapper.find('#email_or_username');
      expect(emailInput.exists()).toBe(true);
  
      // Check if password input exists
      const passwordInput = wrapper.find('#password');
      expect(passwordInput.exists()).toBe(true);
  
      // Check if submit button exists
      const submitButton = wrapper.find('button[type="submit"]');
      expect(submitButton.exists()).toBe(true);
    });

    it('updates email_or_username data when input changes', async () => {
      const wrapper = mount(Login);
      const input = wrapper.find('#email_or_username');
      await input.setValue('test@example.com');
      expect(wrapper.vm.email_or_username).toBe('test@example.com');
    });
    
    it('updates password data when input changes', async () => {
      const wrapper = mount(Login);
      const input = wrapper.find('#password input');
      await input.setValue('mypassword');
      expect(wrapper.vm.userPassword).toBe('mypassword');
    });
    
    it('displays an error message when errorMessage is set', async () => {
      const wrapper = mount(Login);
      wrapper.vm.errorMessage = 'Invalid username or password.';
      await wrapper.vm.$nextTick();
      expect(wrapper.find('.error-message').text()).toBe('Invalid username or password.');
    });
  });