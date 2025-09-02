// PetOverviewDetailCard.spec.js
import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import PetOverviewDetailCard from '@/components/homepage/PetOverviewDetailCard.vue'
import PetService from '@/services/petService.js'
import ConfirmationDialog from '@/components/ConfirmationDialog.vue'
import Button from 'primevue/button';

// Mock PetService methods so they don't do real API calls
vi.mock('@/services/petService.js', () => ({
  default: {
    deletePet: vi.fn(),
  },
}));

describe('PetOverviewDetailCard.vue', () => {
  const petMockWithImages = {
    pet_id: 1,
    name: 'Buddy',
    age: 4,
    breed: 'Labrador',
    size: 'Large',
    color: 'Black',
    adoption_status: 'Available',
    created_at: '2023-01-15T10:00:00Z',
    center: 101,
    images: [{ image_url: 'https://example.com/image1.jpg' }],
  };

  const petMockWithoutImages = {
    pet_id: 2,
    name: 'Charlie',
    age: null,
    breed: 'Poodle',
    size: 'Small',
    color: 'White',
    adoption_status: 'Pending',
    created_at: '2023-01-20T15:30:00Z',
    center: 102,
    images: [],
  };

  let wrapper;

  beforeEach(() => {
    vi.resetAllMocks();
    PetService.deletePet.mockResolvedValue();
  });

  it('renders pet details with images', () => {
    wrapper = mount(PetOverviewDetailCard, {
      props: {
        pet: petMockWithImages,
        isEmployee: false,
      },
    });

    expect(wrapper.text()).toContain('Name:');
    expect(wrapper.text()).toContain('Buddy');
    expect(wrapper.text()).toContain('Age:');
    expect(wrapper.text()).toContain('4');
    expect(wrapper.text()).toContain('Breed:');
    expect(wrapper.text()).toContain('Labrador');

    const img = wrapper.find('img');
    expect(img.attributes('src')).toBe(petMockWithImages.images[0].image_url);
  });

  it('renders pet details without images and displays fallback text', () => {
    wrapper = mount(PetOverviewDetailCard, {
      props: {
        pet: petMockWithoutImages,
        isEmployee: false,
      },
    });

    expect(wrapper.text()).toContain('Available N/A');

    const img = wrapper.find('Image');
    expect(img.exists()).toBe(false); // No image rendered
  });

  it('shows Edit and Delete buttons only for employees', () => {
    // Non-employee user
    wrapper = mount(PetOverviewDetailCard, {
      props: {
        pet: petMockWithImages,
        isEmployee: false,
      },
    });
  
    // Ensure buttons do not exist
    expect(wrapper.findComponent({ props: { label: 'Edit Pet' } }).exists()).toBe(false);
    expect(wrapper.findComponent({ props: { label: 'Delete Pet' } }).exists()).toBe(false);
  });

  it('triggers delete confirmation dialog', async () => {
    // Mount the component with the mock pet and employee permissions
    wrapper = mount(PetOverviewDetailCard, {
      props: {
        pet: petMockWithImages,
        isEmployee: true,
      },
      global: {
        components: { Button, ConfirmationDialog }, // Register any globally used components
      },
    });
  
    // Locate the Delete Pet button
    const deleteButton = wrapper.find('[data-testid="delete-pet-button"]');
    expect(deleteButton.exists()).toBe(true);

    await deleteButton.trigger('click');
  
    // Wait for reactivity to update the DOM
    await wrapper.vm.$nextTick();
  
    // Verify the ConfirmationDialog is rendered
    const confirmationDialog = wrapper.findComponent(ConfirmationDialog);
    expect(confirmationDialog.exists()).toBe(true);
  
    // Emit the confirm event and check the delete call
    await confirmationDialog.vm.$emit('confirm');
    expect(PetService.deletePet).toHaveBeenCalledWith(petMockWithImages.pet_id);
  });

  it('handles canceling deletion', async () => {
    wrapper = mount(PetOverviewDetailCard, {
      props: {
        pet: petMockWithImages,
        isEmployee: true,
      },
    });

    // Locate the Delete Pet button
    const deleteButton = wrapper.find('[data-testid="delete-pet-button"]');
    expect(deleteButton.exists()).toBe(true);

    await deleteButton.trigger('click');

    const confirmationDialog = wrapper.findComponent({ name: 'ConfirmationDialog' });
    await confirmationDialog.vm.$emit('cancel');

    expect(PetService.deletePet).not.toHaveBeenCalled();
  });
});
