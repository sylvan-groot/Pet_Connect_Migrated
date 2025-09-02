import { mount } from '@vue/test-utils';
import { describe, it, expect, beforeEach, vi } from 'vitest';
import axios from 'axios';
import ShelterOverview from '../src/components/SheltersOverview.vue';
import { DataTable, Column, Button, Tag, InputText } from 'primevue';

// Mock axios for API requests
vi.mock('axios');

describe('ShelterOverview.vue', () => {
    let wrapper;

    // Mock data for shelters
    const mockShelters = [
        {
            center_id: 1,
            name: 'Happy Paws',
            email: 'info@happypaws.com',
            phone_number: '555-1234',
            address: '123 Happy St.',
            website: 'https://happypaws.com',
            status: 'pending',
        },
        {
            center_id: 2,
            name: 'Safe Haven',
            email: 'contact@safehaven.com',
            phone_number: '555-5678',
            address: '456 Safe Ave.',
            website: 'https://safehaven.com',
            status: 'approved',
        },
    ];

    beforeEach(() => {
        // Mock axios response
        axios.get.mockResolvedValue({ data: mockShelters });
        axios.post.mockResolvedValue({ status: 200 });

        wrapper = mount(ShelterOverview, {
            global: {
                components: { DataTable, Column, Button, Tag, InputText },
            },
        });
    });

    it('fetches and displays shelter data correctly', async () => {
        await wrapper.vm.$nextTick();

        // Check if data fetch was successful
        expect(axios.get).toHaveBeenCalledWith('/api/shelters/');
        expect(wrapper.vm.shelters).toEqual(mockShelters);

        // Check if the table contains shelter details
        expect(wrapper.text()).toContain('Happy Paws');
        expect(wrapper.text()).toContain('Safe Haven');
    });

    it('renders status tags correctly', async () => {
        await wrapper.vm.$nextTick();

        const tags = wrapper.findAllComponents(Tag);

        // Check if the number of tags matches the shelter count
        expect(tags.length).toBe(mockShelters.length);

        // Check tag severity for each status
        // Pending
        expect(tags[0].props('severity')).toBe('warning');
        // Approved
        expect(tags[1].props('severity')).toBe('success');
    });

    it('calls API and updates status when approving a shelter', async () => {
        await wrapper.vm.$nextTick();

        // Find the approve button for the first shelter
        const approveButton = wrapper.findAllComponents(Button).find((btn) =>
            btn.text().includes('Approve')
        );

        // Simulate a click on the approve button
        await approveButton.trigger('click');

        // Check if the API call was made
        expect(axios.post).toHaveBeenCalledWith('/api/shelters/1/set-status/', {
            status: 'approved',
        });

        // Verify the shelter's status is updated in the UI
        expect(wrapper.vm.shelters[0].status).toBe('approved');
    });

    it('displays a search input box', async () => {
        const searchInput = wrapper.findComponent(InputText);

        // Check if the search input box exists
        expect(searchInput.exists()).toBe(true);

        // Simulate entering a search term
        await searchInput.setValue('Safe Haven');
        expect(wrapper.vm.searchText).toBe('Safe Haven');
    });

    it('refreshes shelters on clicking the refresh button', async () => {
        // Find the refresh button by looking for the button with the class 'pi-refresh'
        const refreshButton = wrapper.findAllComponents(Button).find((btn) =>
            btn.classes().includes('pi-refresh')
        );

        // Ensure the button exists
        expect(refreshButton.exists()).toBe(true);

        // Simulate clicking the refresh button
        await refreshButton.trigger('click');

        // Check if the API call was made
        expect(axios.get).toHaveBeenCalledWith('/api/shelters/');
    });
});
