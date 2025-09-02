<template>
  <Card>
    <template #content>
      <div class="flex md:flex-row flex-col flex-wrap mb-4">
        <div class="m-2">
          <Select
            optionLabel="name"
            @change="updateCenter"
            placeholder="Select adoption center"
            :options="adoptionCenterChoices"
            showClear
          ></Select>
        </div>
        <div class="m-2">
          <Select
            v-model="petFilter.adoptionStatus"
            :options="adoptionStatusChoices"
            placeholder="Select adoption status"
            showClear
          ></Select>
        </div>
        <div class="m-2">
          <Select
            v-model="petFilter.gender"
            placeholder="Select gender"
            :options="genderChoices"
            showClear
          ></Select>
        </div>
        <div class="m-2">
          <InputText v-model="petFilter.compatibility" placeholder="Compatibility" />
        </div>
        <div class="m-2">
          <InputText v-model="petFilter.health" placeholder="Health" />
        </div>
        <div class="m-2">
          <InputText v-model="petFilter.personality" placeholder="Personality" />
        </div>
      </div>
      <div class="mb-4 flex space-x-2 items-center">
        <label for="weightRange" class="font-medium">Weight (kg):</label>
        <div class="flex flex-col items-center" style="width: 50%">
          <div class="flex justify-between w-full">
            <span>{{ weightRange[0] }} kg</span>
            <span>{{ weightRange[1] }} kg</span>
          </div>
          <Slider class="mt-2" v-model="weightRange" :min="0" :max="250" :step="1" range style="width: 100%" />
        </div>
      </div>
      <div class="mb-4 flex space-x-2 items-center">
        <label for="ageRange" class="font-medium">Age (years):</label>
        <div class="flex flex-col items-center" style="width: 50%">
          <div class="flex justify-between w-full">
            <span>{{ ageRange[0] }} years</span>
            <span>{{ ageRange[1] }} years</span>
          </div>
          <Slider class="mt-2" v-model="ageRange" :min="0" :max="40" :step="1" range style="width: 100%" />
        </div>
      </div>
      <Button @click="applyFilters" class="p-2">Apply Filters</Button>
    </template>
  </Card>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import Select from 'primevue/select'
import InputText from 'primevue/inputtext'
import Button from 'primevue/button'
import Slider from 'primevue/slider'
import axios from 'axios'

const emit = defineEmits(['filter-applied'])

const petFilter = ref({
  species: '',
  breed: '',
  ageMin: '',
  ageMax: '',
  z: '',
  weightMin: '',
  weightMax: '',
  adoptionStatus: '',
  gender: '',
  compatibility: '',
  health: '',
  personality: '',
})

const speciesChoices = ref([])
const breedChoices = ref([])
const adoptionCenterChoices = ref(['Center1', 'Center2', 'Center3']) // Replace with actual adoption center options
const genderChoices = ref(['Male', 'Female', 'Unknown'])
const adoptionStatusChoices = ref(['Available', 'Pending', 'Adopted'])
const petBreed = ref(null)
const shelters = ref([])

const applyFilters = () => {
  emit('filter-applied', {
    ...petFilter.value,
    weightRange: weightRange.value,
    ageRange: ageRange.value,
  })
}

const updateCenter = (center) => {
  if(center.value === null) {
    petFilter.value.adoptionCenter = ''
    return
  }
  petFilter.value.adoptionCenter = center.value.id
}

onMounted(async () => {
  try {
    const response = await axios.get('/api/shelters')
    shelters.value = response.data
    adoptionCenterChoices.value = shelters.value.map((shelter) => ({ name: shelter.name, id: shelter.center_id }))
  } catch (error) {
    console.error(error)
  }

  try {
    const response = await axios.get('/api/pets/species-breeds')
    petBreed.value = response.data

    speciesChoices.value = petBreed.value.map((species) => species.label)
  } catch (error) {
    console.error(error)
  }
})

const weightRange = ref([0, 250])
const ageRange = ref([0, 40])

const getBreedsForSpecies = (species) => {
  const speciesData = petBreed.value.find((item) => item.label === species)
  return speciesData ? speciesData.items.map((item) => item.label) : []
}

// Update the breed choices when the species changes
const updateBreeds = () => {
  if (petFilter.value.species) {
    breedChoices.value = getBreedsForSpecies(petFilter.value.species)
  }
}
</script>

<style scoped>
:deep() {
  .p-card-body {
    padding: 0 !important;
  }
}
</style>
