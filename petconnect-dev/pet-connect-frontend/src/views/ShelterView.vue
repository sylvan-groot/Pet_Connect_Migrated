<template>
  <a class="ml-8 text-3xl" v-if="!isLoading && !shelterData">Shelter not found</a>
  <div v-if="isLoading" class="w-full flex justify-center">
    <ProgressSpinner />
  </div>
  <div v-if="!isLoading && shelterData" class="w-full flex md:flex-row flex-col justify-center">
    <div class="2xl:w-2/4 xl:w-3/4 w-full">
      <div class="flex flex-col md:flex-row gap-4">
        <Card class="flex-shrink-0">
          <template #content>
            <Galleria
              :value="[shelterData.profile_picture]"
              containerStyle="max-width: 400px; border:none;"
            >
              <template #item="slotProps">
                <img :src="slotProps.item" style="width: 100%" />
              </template>
              <template #thumbnail="slotProps">
                <img class="max-w-32" :src="slotProps.item" />
              </template>
            </Galleria>
          </template>
        </Card>
        <div class="w-full h-fit">
          <Card class="w-full">
            <template #title>
              <div class="w-full flex justify-between px-6">
                <p class="text-2xl text-primary">{{ shelterData.name }}</p>
                <Button v-if="isOwner" label="Edit Shelter" @click="openEditDialog" />
              </div>
            </template>
            <template #content>
              <div class="m-2">
                <div class="pl-4">
                  <PetDetailInfoRow left="Email" :right="shelterData.email" />
                  <PetDetailInfoRow left="Phone number" :right="shelterData.phone_number" />
                  <PetDetailInfoRow left="Website" :right="shelterData.website" />
                  <PetDetailInfoRow left="Address" :right="shelterData.address" />
                </div>
                <Button v-if="isLoggedIn" label="contact" @click="openChat()">
                  <i class="pi pi-telegram"></i>
                  <p class="text-sm font-medium" >Start a chat</p>
                </Button>
              </div>
            </template>
          </Card>
          <Card class="w-full mt-2">
            <template #content>
              <div v-if="isLoadingMap" class="w-full h-full flex justify-center items-center">
                <ProgressSpinner />
              </div>
              <div class="h-full min-h-52" v-if="markerPos.length">
                <l-map
                  class="p-4 h-full min-h-52"
                  :use-global-leaflet="false"
                  ref="map"
                  v-model:zoom="zoom"
                  :center="markerPos"
                >
                  <l-tile-layer
                    url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                    layer-type="base"
                    name="OpenStreetMap"
                  ></l-tile-layer>
                  <l-marker :lat-lng="markerPos"></l-marker>
                </l-map>
              </div>

              <div v-if="!isLoadingMap && !markerPos.length">
                No location can be shown at this moment
              </div>
            </template>
          </Card>
        </div>
      </div>
      <Fieldset class="mt-2">
        <template #legend>
          <p class="text-2xl text-primary">Description</p>
        </template>
        <p class="whitespace-pre-wrap">{{ shelterData.description }}</p>
      </Fieldset>
      <ShelterChatManage v-if="id" />
      <ShelterJoinCode />
      <PetCarousel
        class="mx-0 mt-8"
        v-if="shelterData && shelterPets.length > 0"
        :allow-back-button="false"
        :custom-list-items="shelterPets"
        :is-employee="isEmployee"
        custom-title="Available animals"
        :shelter-id="id"
        @onPetCreated="updateAnimals"
        @pet-updated="updateAnimals"
        @pet-deleted="refreshPetSection"/>
      <Card class="mt-8" v-else>
        <template #title>This shelter does not have any pets
        </template>
        <template #content>
          <AddAnimalDialog @onPetCreated="updateAnimals()" :shelter-id="id" />
        </template>
      </Card>
      <Dialog v-model:visible="visible" modal header="Edit Shelter" :style="{ width: '25rem' }">
        <ShelterForm :shelter="shelterData" @shelter-updated="handleShelterUpdated" />
      </Dialog>
    </div>
  </div>
</template>

<script setup>
import { useRoute } from 'vue-router'
import { onMounted, ref } from 'vue'

import 'leaflet/dist/leaflet.css'
import { LMap, LMarker, LTileLayer } from '@vue-leaflet/vue-leaflet'
import PetCarousel from '@/components/homepage/PetCarousel.vue'
import PetDetailInfoRow from '@/components/PetDetailInfoRow.vue'
import ShelterService from '@/services/shelterService.js'
import MapService from '@/services/mapService.js'
import userService from '@/services/userService.js'
import chatService from '@/services/chatService.js'
import ShelterChatManage from '@/components/shelter/ShelterChatManage.vue'
import ShelterManageEmployees from '@/components/shelter/ShelterJoinCode.vue'
import shelterService from '@/services/shelterService.js'
import AddAnimalDialog from '@/components/AddAnimalDialog.vue'
import ShelterJoinCode from '@/components/shelter/ShelterJoinCode.vue'
import ShelterForm from '@/components/ShelterForm.vue'

const shelterData = ref(null)
const isLoading = ref(true)
const isLoadingMap = ref(true)
const zoom = ref(15)
const markerPos = ref([])
const shelterPets = ref([])
const isOwner = ref(false)
const isLoggedIn = ref(userService.token)
const isEmployee = ref(false)
const visible = ref(false)
const route = useRoute()
const id = ref(null)

// Handle test-specific environment logic
if (process.env.NODE_ENV === 'test') {
  id.value = 1
} else {
  id.value = route.params.id
}

async function getShelter() {
  try {
    let response = await ShelterService.getShelterById(id.value)
    if (response.status !== 200) {
      shelterData.value = null
      return
    }

    shelterData.value = response.data

    response = await ShelterService.getShelterAnimals(id.value)
    shelterPets.value = response.data
    isOwner.value = userService.getUserId() === shelterData.value.owner
    isEmployee.value = await shelterService.isEmployee(id.value)
    isLoading.value = false

    await addressToCoordinates(shelterData.value.address)

  } catch (error) {
    console.error(error)
  } finally {
    isLoading.value = false
  }
}

async function addressToCoordinates(address) {
  try {
    const response = await MapService.getAddressToCoordinates(address)
    if (response.status !== 200 || response.data.length === 0) {
      return
    }
    markerPos.value = [response.data[0].lat, response.data[0].lon]
  } catch (error) {
    console.error(error)
  } finally {
    isLoadingMap.value = false
  }
}

function openChat(){
  chatService.openChat(shelterData.value.center_id)
}

async function updateAnimals() {
  const response = await ShelterService.getShelterAnimals(id.value)
  shelterPets.value = response.data
}

async function refreshPetSection() {
  try {
    await updateAnimals()
  } catch (error) {
    console.error("Failed to refresh pet section:' error")
  }
}

function openEditDialog() {
  visible.value = true
}

function handleShelterUpdated() {
  getShelter()
}

onMounted(getShelter)
</script>

<style scoped>
:deep() {
  .p-fieldset-content-container,
  .p-fieldset-content {
    height: 100%;
  }
}
</style>
