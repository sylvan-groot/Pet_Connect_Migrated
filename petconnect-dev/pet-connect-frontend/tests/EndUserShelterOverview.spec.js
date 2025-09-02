import { mount, shallowMount } from '@vue/test-utils';
import { describe, it, expect, beforeEach, vi } from 'vitest';
import axios from 'axios';
import ShelterList from '../src/components/EndUserShelterOverview.vue';
import Card from 'primevue/card';
import Button from 'primevue/button';

// Mock axios for API requests
vi.mock('axios');

describe('ShelterList.vue', () => {

    let wrapper;

    // Mock data for shelters
    const mockSheltersData = [
        {
            center_id: 1,
            name: "Happy Tails Center",
            address: "123 Main St, Springfield",
            description: "A friendly place for pets.",
            profile_picture: "/src/assets/images/center1.png",
        },
        {
            center_id: 2,
            name: "Paws & Claws Shelter",
            address: "456 Elm St, Springfield",
            description: "Caring for all furry friends.",
            profile_picture: "/src/assets/images/center2.png",
        }
    ];

    beforeEach(() => {
        axios.get.mockResolvedValue({ data: mockSheltersData });
        wrapper = mount(ShelterList, {
            global: {
                components: { Card, Button }
            }
        });
    });

    it('fetches and displays shelters correctly', async () => {
        // Wait for the fetchShelters function to complete
        await wrapper.vm.$nextTick(); 

        // Check if the correct number of cards is rendered
        const cards = wrapper.findAllComponents(Card);
        expect(cards.length).toBe(mockSheltersData.length);

        // Check if the first shelter's name, address, and description are displayed
        const firstShelter = mockSheltersData[0];
        const firstCard = cards.at(0);
        expect(firstCard.text()).toContain(firstShelter.name);
        expect(firstCard.text()).toContain(firstShelter.address);
        expect(firstCard.text()).toContain(firstShelter.description);
    });

    it('renders shelter details button with correct link', async () => {
        await wrapper.vm.$nextTick();

        const buttons = wrapper.findAllComponents(Button);
        expect(buttons.length).toBe(mockSheltersData.length);

        // Check the first button's link
        const firstButton = buttons.at(0);
        expect(firstButton.attributes('to')).toBe(`/shelter/${mockSheltersData[0].center_id}`);
        expect(firstButton.text()).toBe('Details');
    });

    it('displays shelter name in alt attribute if profile picture is missing', async () => {
        const mockDataWithMissingImage = [
            {
                center_id: 3,
                name: "Happy Tails Center",
                address: "789 Oak St, Springfield",
                description: "We don't have a profile picture.",
                // Missing profile picture
                profile_picture: null,
            }
        ];
        axios.get.mockResolvedValue({ data: mockDataWithMissingImage });
    
        await wrapper.vm.$nextTick();
    
        const image = wrapper.find('img');
        // Check that the alt attribute matches the shelter's name
        expect(image.attributes('alt')).toBe(mockDataWithMissingImage[0].name);
    });

    it('renders no cards when the shelter data is empty', async () => {
        const emptyMockSheltersData = []; // Empty data
    
        // Mock the API call to return empty data
        axios.get.mockResolvedValueOnce({ data: emptyMockSheltersData });
    
        // Re-mount the component to trigger the updated API call
        wrapper = mount(ShelterList, {
            global: {
                components: { Card, Button }
            }
        });
    
        // Wait for the Vue lifecycle to complete
        await wrapper.vm.$nextTick();
    
        // Ensure no cards are rendered
        const cards = wrapper.findAllComponents(Card);
        expect(cards.length).toBe(0);
    });
});
