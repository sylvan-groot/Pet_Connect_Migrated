<template>
  <h1
    v-if="!mainOverviewItems"
    class="mt-8 font-black text-xl md:text-3xl lg:text-5xl w-full text-center"
  >
    No animals registered yet. Come back later
  </h1>
  <div class="w-full pt-4" v-if="mainOverviewItems">
    <PetCarousel
      v-for="card in (searchData || filterData ? [mainOverviewItems[0]] : mainOverviewItems)"
      :search="searchData"
      :filter="filterData"
      :card="card"
      :key="card"
    />
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import axios from 'axios'
import PetCarousel from '@/components/homepage/PetCarousel.vue'

const props = defineProps({
  searchData: {
    default: null,
    required: true,
  },
  filterData: {
    default: null,
    required: true,
  },
})

const mainOverviewItems = ref(null)

onMounted(async () => {
  try {
    const response = await axios.get('/api/pets/species-and-breeds')
    // Incase there is one specie in the backend, json will convert it to an object, this wouldnt happen in typescript :) ......
    mainOverviewItems.value = Array.isArray(response.data) ? response.data : [response.data]

  } catch (error) {
    console.error(error)
  }
})
</script>

<style scoped></style>
