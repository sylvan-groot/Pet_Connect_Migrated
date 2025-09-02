<template>
  <Card :key="props.card" v-if="customListItems || props.card">
    <template #title>
      <div class="flex">
        <Button
          class="mx-2"
          v-if="isInSubMenu && props.allowBackButton"
          @click="goBack"
          icon="pi pi-angle-left"
          variant="text"
          rounded
        />
        <p v-if="!customTitle" class="font-semibold text-primary">{{
            search && isInSubMenu ? 'Search' : props.card.name
          }}</p>
        <p v-else class="font-semibold text-primary">{{ customTitle }}</p>
        <p class="ml-2 font-semibold text-sm text-primary" v-if="!customListItems">
          {{ isInSubMenu ? currentPets.length : props.card.items.length }}
        </p>
        <p class="ml-2 mr-4 font-semibold text-sm text-primary" v-else>
          {{ customListItems.length }}</p>
        <AddAnimalDialog @onPetCreated="emit('onPetCreated')" :shelter-id="shelterId"/>
      </div>
    </template>
    <template #content>
      <div class="flex flex-row flex-wrap h-fit md:justify-start justify-center">
        <Carousel
          v-if="!isInSubMenu && !customListItems"
          class="w-full md:w-fit"
          :value="props.card.items"
          :numVisible="6"
          :numScroll="1"
          :responsiveOptions="responsiveOptions"
          circular
        >
          <template #item="slotProps">
            <PetOverviewBreedCard
              @card-clicked="onCardClicked"
              :breed="slotProps.data.name"
              :image="slotProps.data.images"
              @pet-updated="emit('pet-updated')"
            ></PetOverviewBreedCard>
          </template>
        </Carousel>
        <div v-else v-for="item in customListItems ?? currentPets" :key="item">
          <PetOverviewDetailCard @card-clicked="onCardClicked"
                                 :is-employee="props.isEmployee"
                                 :pet="item"
                                 @pet-updated="emit('pet-updated')"
                                  @pet-deleted="emit('pet-deleted')"
          >

          </PetOverviewDetailCard>
        </div>
        <div v-if="!currentPets.length && isInSubMenu && !customListItems">
          <p class="ml-2 font-semibold text-md">No pets found.</p>
        </div>
      </div>
    </template>
  </Card>
</template>
<script setup>
import {onMounted, ref, watch} from 'vue'
import PetOverviewBreedCard from '@/components/homepage/PetOverviewBreedCard.vue'
import PetOverviewDetailCard from '@/components/homepage/PetOverviewDetailCard.vue'
import axios from 'axios'
import router from '@/router/index.js'
import AddAnimalDialog from '@/components/AddAnimalDialog.vue'

const responsiveOptions = ref([
  {
    breakpoint: '1400px',
    numVisible: 6,
    numScroll: 1,
  },
  {
    breakpoint: '1200px',
    numVisible: 5,
    numScroll: 1,
  },
  {
    breakpoint: '1100px',
    numVisible: 4,
    numScroll: 1,
  },
  {
    breakpoint: '1000px',
    numVisible: 3,
    numScroll: 1,
  },
  {
    breakpoint: '767px',
    numVisible: 1,
    numScroll: 1,
  },
])
const isInSubMenu = ref(false)
const currentPets = ref([])
const emit = defineEmits(['onPetCreated', 'pet-updated'])
const props = defineProps({
  card: {
    required: false,
  },
  shelterId: {
    required: false,
  },
  search: {
    required: false,
    default: null,
  },
  customListItems: {
    required: false,
    default: null,
  },
  customTitle: {
    required: false,
    default: null,
  },
  filter: {
    default: null,
  },
  allowBackButton: {
    required: false,
    default: true,
  },
  isEmployee: {
    required: false,
    default: false,
  },
})

onMounted(() => {
  if (props.customListItems != null && !props.card) {
    isInSubMenu.value = true
    return
  }

  // isInSubMenu.value = true
})

watch(
  () => [props.search, props.filter],
  async () => {
    isInSubMenu.value = true // extend the page
    try {
      if (props.search == null && props.filter == null) {
        const response = await axios.get(`/api/pets/breeds/${props.card.name}`)
        currentPets.value = response.data
        isInSubMenu.value = false
        return
      }

      const getFilterParams = () => ({
        species: props.filter?.species,
        breed: props.filter?.breed,
        ageMin: props.filter?.ageMin,
        ageMax: props.filter?.ageMax,
        adoptionCenter: props.filter?.adoptionCenter,
        weightMin: props.filter?.weightMin,
        weightMax: props.filter?.weightMax,
        adoptionStatus: props.filter?.adoptionStatus,
        gender: props.filter?.gender,
        compatibility: props.filter?.compatibility,
        health: props.filter?.health,
        personality: props.filter?.personality,
      });

      if (props.search && !props.filter) {
        const response = await axios.post(`/api/pets/search/`, props.search);
        currentPets.value = response.data;
      } else if (!props.search && props.filter) {
        const response = await axios.get(`/api/pets/filter/`, {
          params: getFilterParams(),
        });
        currentPets.value = response.data;
      } else if (props.search && props.filter) {
        const [searchResponse, filterResponse] = await Promise.all([
          axios.post(`/api/pets/search/`, props.search),
          axios.get(`/api/pets/filter/`, {params: getFilterParams()}),
        ]);

        const searchResults = searchResponse.data;
        const filterResults = filterResponse.data;

        currentPets.value = searchResults.filter(item =>
          filterResults.some(filterItem => filterItem.pet_id === item.pet_id)
        );
      }
    } catch (error) {
      console.error(error)
    }
  },
  {deep: true},
)

async function onCardClicked(item) {
  if (!isInSubMenu.value) {
    isInSubMenu.value = true
    try {
      const response = await axios.get(`/api/pets/breeds/${item}`)
      currentPets.value = response.data
    } catch (error) {
      console.error(error)
    }
  } else {
    router.push('/pet-details/' + item)
  }
}

function goBack() {
  isInSubMenu.value = false
}

function updateAnimals() {
  // logic to update animals
}

</script>
