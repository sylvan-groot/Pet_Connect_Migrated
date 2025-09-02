<template>
  <div class="flex justify-center w-full flex-col items-center">
    <div class="w-full mx-2 md:w-2/3 md:mx-0">
      <search-bar @on-search-changed="setSearchData" class="mt-12" />
      <PetFilter @filter-applied="applyFilter" class="mt-4" />
      <PetsOverview :search-data="searchData" :filter-data="filterData" />
    </div>
  </div>
</template>
<script setup>
import SearchBar from '@/components/homepage/SearchBar.vue'
import PetsOverview from '@/components/homepage/PetsOverview.vue'
import PetFilter from '@/components/PetFilters.vue'
import { ref } from 'vue'

const searchData = ref(null)
const filterData = ref(null)

function setSearchData(data) {
  searchData.value = data
}

function applyFilter(data) {
  filterData.value = {
    ...data,
    weightMin: data.weightRange[0],
    weightMax: data.weightRange[1],
    ageMin: data.ageRange[0],
    ageMax: data.ageRange[1],
  }
}
</script>

<style scoped></style>
