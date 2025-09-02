import { mount } from '@vue/test-utils'
import { describe, it, expect,  beforeEach } from 'vitest'
import HomepageText from '@/components/homepage/HomepageText.vue'
import SearchBar from '@/components/homepage/SearchBar.vue'
import PetsOverview from '@/components/homepage/PetsOverview.vue'
import AnimalOverview from '@/views/AnimalOverview.vue'

describe('HomeView', () => {
  let wrapper

  beforeEach(() => {
    wrapper = mount(AnimalOverview, {
      global: {
        components: {
          SearchBar,
          PetsOverview,
        },
      },
    })
  })


  it('renders SearchBar component', () => {
    const searchBar = wrapper.findComponent(SearchBar)
    expect(searchBar.exists()).toBe(true)
  })

  it('renders PetsOverview component', () => {
    const petsOverview = wrapper.findComponent(PetsOverview)
    expect(petsOverview.exists()).toBe(true)
  })

  it('updates searchData when SearchBar emits onSearchChanged', async () => {
    const searchBar = wrapper.findComponent(SearchBar)
    const searchData = { species: 'Dog', search: 'Buddy' }

    await searchBar.vm.$emit('onSearchChanged', searchData)
    expect(wrapper.vm.searchData).toEqual(searchData)
  })
})
