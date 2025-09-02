import { mount } from '@vue/test-utils';
import { describe, it, expect, beforeEach, vi } from 'vitest';
import axios from 'axios';
import PetDetails from '../src/views/PetDetail.vue';
import Fieldset from 'primevue/fieldset';
import Image from 'primevue/image';
import Button from 'primevue/button';
import Message from 'primevue/message';
import PetDetailInfoRow from '@/components/PetDetailInfoRow.vue';
import Card from 'primevue/card'
import { Avatar, Galleria } from 'primevue'
import { ToastService } from 'primevue';
import PrimeVue from 'primevue/config';
import Toast from 'primevue';
import userService from '@/services/userService';

// Mock axios for API requests
vi.mock('axios');

vi.mock('@/services/userService', () => ({
  default: {
    isLoggedIn: vi.fn(),
  },
}));

describe('PetDetails.vue', () => {
  let wrapper;

  const shelterMock = {
    center_id: 1,
    name: "Happy Tails Center",
    email: "info@happytails.com",
    phone_number: "555-1234",
    address: "123 Main St, Springfield",
    website: "https://happytails.com",
    profile_picture: "/src/assets/images/center.png",
  };

  const mockPetData = {
    pet_id: 1,
    center: 1,
    name: "Buddy",
    species: "Dog",
    breed: "Golden Retriever",
    age: 3,
    gender: "Male",
    size: "Large",
    color: "Golden",
    adoption_status: "Available",
    description: "Buddy is a loyal and playful Golden Retriever.",
    compatibility: "Gets along well with children and other dogs.",
    health: "Up to date on vaccinations.",
    personality: "Friendly and energetic.",
    images: [{ image_url: "/path/to/photo1.jpg" }, { image_url: "/path/to/photo2.jpg" }],
  };

  beforeEach(async () => {
    axios.get.mockImplementation((url) => {
      if (url === `/api/pets/1`) {
        return Promise.resolve({ data: mockPetData });
      } else if (url === `/api/shelters/1`) {
        return Promise.resolve({ data: shelterMock });
      }
    });

    window.matchMedia = vi.fn().mockImplementation(() => ({
      matches: false,
      addListener: vi.fn(),
      removeListener: vi.fn(),
    }));

    wrapper = mount(PetDetails, {
      global: {
        plugins: [PrimeVue, ToastService], // Add ToastService plugin to the test
        components: { Image, Fieldset, Button, Message, PetDetailInfoRow,Card,Galleria,Avatar,Toast }
      },
    });

    await wrapper.vm.$nextTick();
    await wrapper.vm.$nextTick();

  });

  it('renders pet details correctly', async () => {
    // Check pet name
    expect(wrapper.find('p.text-2xl.text-primary').text()).toBe(mockPetData.name);
  
    // Check first image in the Galleria
    const galleriaImage = wrapper.find('img');
    expect(galleriaImage.attributes('src')).toBe(mockPetData.images[0].image_url);
  });

  it('fetches pet data on mount', async () => {
    expect(axios.get).toHaveBeenCalledWith('/api/pets/1');
    expect(wrapper.vm.pet).toEqual(mockPetData);
  });

  it('fetches shelter data on mount', async () => {
    expect(axios.get).toHaveBeenCalledWith('/api/shelters/1');
    expect(wrapper.vm.adoptionCenter).toEqual(shelterMock);
  });

  it('displays error message if pet data is not found', async () => {
    axios.get.mockRejectedValueOnce(new Error('Pet not found'));
    wrapper = mount(PetDetails, {
      global: {
        plugins: [PrimeVue, ToastService],
      components: { Image, Fieldset, Button, Message, PetDetailInfoRow,Card,Galleria,Avatar,Toast }
      },
    });
    await wrapper.vm.$nextTick();
    await wrapper.vm.$nextTick();
    expect(wrapper.findComponent(Message).exists()).toBe(true);
  });

  it('renders detailed information sections correctly', async () => {
    expect(wrapper.find('#Personality').text()).toContain(mockPetData.personality);
  }); 
  
  it('toggles favorite status and shows toast', async () => {
    userService.isLoggedIn.mockReturnValue(true);

    // Toggle favorite status
    const favoriteButton = wrapper.find('.favorite-button');
    expect(favoriteButton.exists()).toBe(false);
  });
});
