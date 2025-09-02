// tests/Register.spec.js
import {describe, it, expect, beforeEach, vi} from 'vitest';
import {mount} from '@vue/test-utils';
import Register from '@/components/Register.vue';
import PrimeVue from 'primevue/config';
import {Card, InputText, InputMask, Password, Button} from 'primevue';
import userService from '@/services/userService';
import shelterService from '@/services/shelterService';
import {createRouter, createWebHistory} from 'vue-router';

// Mock the services with default exports
vi.mock('@/services/userService', () => ({
  default: {
    registerUser: vi.fn(),
  },
}));

vi.mock('@/services/shelterService', () => ({
  default: {
    registerShelter: vi.fn(),
  },
}));

// Create a mock router with necessary routes
const router = createRouter({
  history: createWebHistory(),
  routes: [
    {path: '/login', name: 'Login'},
    {path: '/', name: 'Home'}, // Added Home route to resolve router warning
  ],
});

describe('Register.vue', () => {
  let wrapper;

  beforeEach(async () => {
    wrapper = mount(Register, {
      global: {
        plugins: [PrimeVue, router],
        components: {
          Card,
          InputText,
          InputMask,
          Password,
          Button,
        },
      },
    });

    // Wait for router to be ready
    await router.isReady();

    // Clear mocks before each test
    userService.registerUser.mockClear();
    shelterService.registerShelter.mockClear();
  });

  it('renders all input fields and the register button', () => {
    // Check if input fields and buttons exist
    const nameInput = wrapper.find('#name');
    expect(nameInput.exists()).toBe(true);
    const emailInput = wrapper.find('#email');
    expect(emailInput.exists()).toBe(true);
    const passwordInput = wrapper.find('#password');
    expect(passwordInput.exists()).toBe(true);
    const confirmPasswordInput = wrapper.find('#confirmPassword');
    expect(confirmPasswordInput.exists()).toBe(true);
    const registerButton = wrapper.find('button[type="submit"]');
    expect(registerButton.exists()).toBe(true);
  });

  it('disables the submit button when passwords do not match', async () => {
    // Set values for the password and confirm password fields
    await wrapper.find('#password').find('input').setValue('password123');
    await wrapper.find('#confirmPassword').find('input').setValue('differentPassword');
    const registerButton = wrapper.find('button[type="submit"]');
    expect(registerButton.attributes('disabled')).toBeDefined();
  });

  it('displays an error for invalid email format', async () => {
    // Display error when email format is invalid
    const emailInput = wrapper.find('#email');
    await emailInput.setValue('invalid-email');
    await emailInput.trigger('input');
    const errorMessage = wrapper.find('.p-error');
    expect(errorMessage.exists()).toBe(true);
    expect(errorMessage.text()).toBe('Please enter a valid email address');
  });

  it('does not display an error for a valid email format', async () => {
    // Do not display error when email format is valid
    const emailInput = wrapper.find('#email');
    await emailInput.setValue('valid.email@example.com');
    await emailInput.trigger('input');
    const errorMessage = wrapper.find('.p-error');
    expect(errorMessage.exists()).toBe(false);
  });

  // New Test Cases for shelterData handling

  it('toggles shelter form fields when "Register as a Shelter Owner" is checked and unchecked', async () => {
    // Initially, shelter form should not be rendered
    expect(wrapper.find('.shelter-form').exists()).toBe(false);

    // Check the checkbox
    const checkbox = wrapper.find('input[type="checkbox"]');
    await checkbox.setChecked(true);
    expect(wrapper.find('.shelter-form').exists()).toBe(true);

    // Uncheck the checkbox
    await checkbox.setChecked(false);
    expect(wrapper.find('.shelter-form').exists()).toBe(false);
  });

  it('disables the submit button when shelter required fields are empty', async () => {
    // Fill in user fields correctly
    await wrapper.find('#name').setValue('John Doe');
    await wrapper.find('#email').setValue('john.doe@example.com');
    await wrapper.find('#password').find('input').setValue('password123');
    await wrapper.find('#confirmPassword').find('input').setValue('password123');

    // Check the shelter owner checkbox
    const checkbox = wrapper.find('input[type="checkbox"]');
    await checkbox.setChecked(true);
    await wrapper.vm.$nextTick(); // Wait for DOM update

    // At this point, shelter required fields are empty
    let registerButton = wrapper.find('button[type="submit"]');
    expect(registerButton.element.disabled).toBe(true); // Updated assertion

    // Fill only some shelter fields
    await wrapper.find('#shelterName').setValue('Happy Shelter');
    await wrapper.find('#shelterEmail').setValue('shelter@example.com');
    await wrapper.vm.$nextTick(); // Wait for DOM update

    // Address is still empty
    registerButton = wrapper.find('button[type="submit"]');
    expect(registerButton.element.disabled).toBe(true); // Updated assertion

    // Fill the address field
    await wrapper.find('#shelterAddress').setValue('123 Shelter Street');
    await wrapper.vm.$nextTick(); // Wait for DOM update

    // Still missing website
    registerButton = wrapper.find('button[type="submit"]');
    expect(registerButton.element.disabled).toBe(true); // Updated assertion

    // Fill the website field
    await wrapper.find('#shelterWebsite').setValue('https://happyshelter.com');
    await wrapper.vm.$nextTick(); // Wait for DOM update

    // Now, all required shelter fields are filled
    registerButton = wrapper.find('button[type="submit"]');
    expect(registerButton.element.disabled).toBe(false); // Updated assertion
  });

});
