<template>
  <div class="flex flex-row relative items-center">
    <!-- The Card with the search bar and suggestions -->
    <Card class="grow mr-2" @keydown.enter="onSearchChange">
      <template #content>
        <div class="flex flex-row items-center">
          <!-- Keep your PetBreedSelect if desired -->
          <PetBreedSelect
            :button-label="currentSelectedBreed"
            @onSelect="onBreedSelect"
            :prefix-options="{ label: 'all' }"
          />

          <!-- Search input container -->
          <div class="relative w-full ml-2">
            <!--
              Inline style for uniform height,
              line-height, horizontal padding, and vertical centering.
            -->
            <InputText
              v-model="searchField"
              class="w-full"
              type="text"
              placeholder="Type breed"
              @input="onUserInput"
              :style="{
                height: '2.5rem',
                lineHeight: '2.5rem',
                padding: '0 1rem',
                display: 'inline-flex',
                alignItems: 'center'
              }"
            />

            <!-- Suggestion Dropdown -->
            <ul
              v-if="showSuggestions && filteredSuggestions.length"
              class="absolute w-full z-10"
              :style="{
                backgroundColor: 'var(--p-slate-900)',
                border: '1px solid var(--p-slate-800)',
                borderRadius: '0.25rem',
                boxShadow: '0 4px 8px rgba(0,0,0,0.3)',
                marginTop: '0.25rem',
                listStyle: 'none',
                padding: '0'
              }"
            >
              <li
                v-for="(suggestion, index) in filteredSuggestions"
                :key="index"
                class="cursor-pointer"
                @click="selectSuggestion(suggestion)"
                @mouseover="hoverIndex = index"
                @mouseleave="hoverIndex = null"
                :style="{
                  padding: '0.75rem 1rem',
                  fontSize: '1rem',
                  color: '#fff',
                  backgroundColor: hoverIndex === index
                    ? 'var(--p-primary-500)'
                    : 'transparent'
                }"
              >
                {{ suggestion }}
              </li>
            </ul>
          </div>
        </div>
      </template>
    </Card>

    <!-- The Search Button -->
    <Button
      icon="pi pi-search"
      label="Search"
      @click="onSearchChange"
      :style="{
        height: '2.5rem',
        lineHeight: '2.5rem',
        padding: '0 1rem',
        display: 'inline-flex',
        alignItems: 'center'
      }"
    />
  </div>
</template>

<script setup>
import PetBreedSelect from '@/components/homepage/PetBreedSelect.vue'
import { ref, onMounted } from 'vue'
import { Trie } from '@/utils/Trie'
import axios from 'axios'

const emits = defineEmits(['onSearchChanged'])

const currentSelectedBreed = ref(null)
const searchField = ref('')
const showSuggestions = ref(false)
const filteredSuggestions = ref([])
const hoverIndex = ref(null)

let breedTrie = null

onMounted(async () => {
  try {
    const response = await axios.get('/api/pets/species-breeds')
    const data = response.data

    // Flatten breed names
    const allBreeds = []
    data.forEach(speciesObj => {
      speciesObj.items.forEach(breedObj => {
        if (breedObj.label) {
          allBreeds.push(breedObj.label)
        }
      })
    })

    // Build the Trie with all breed labels
    breedTrie = new Trie()
    allBreeds.forEach(breed => {
      breedTrie.insert(breed)
    })

  } catch (error) {
    console.error('Error fetching species-breeds for trie:', error)
  }
})

function onBreedSelect(item) {
  currentSelectedBreed.value = item.label
}

function onSearchChange() {
  if (currentSelectedBreed.value === 'all') {
    currentSelectedBreed.value = null
  }
  if (!searchField.value) {
    searchField.value = null
  }
  if (!currentSelectedBreed.value && !searchField.value) {
    emits('onSearchChanged', null)
    return
  }
  emits('onSearchChanged', {
    species: currentSelectedBreed.value,
    search: searchField.value
  })
}

/**
 * try exact prefix search first.
 * If no results, fallback to fuzzy with distance <= 2.
 */
function onUserInput() {
  if (!breedTrie || !searchField.value) {
    showSuggestions.value = false
    filteredSuggestions.value = []
    return
  }

  // Try exact prefix matches
  let results = breedTrie.getWordsForPrefix(searchField.value, 8)
  if (results.length === 0) {
    // Fallback to fuzzy search
    results = breedTrie.getFuzzyWordsForPrefix(searchField.value, 2, 8)
  }

  filteredSuggestions.value = results
  showSuggestions.value = results.length > 0
}

function selectSuggestion(suggestion) {
  searchField.value = suggestion
  showSuggestions.value = false
  filteredSuggestions.value = []
}
</script>
