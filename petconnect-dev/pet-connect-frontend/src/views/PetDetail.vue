<template>
  <div v-if="pet" class="w-full flex justify-center">
    <div class="2xl:w-2/4 w-full">
      <div class="flex flex-col md:flex-row gap-4">
        <Card class="flex-shrink-0">
          <template #content>

          <Galleria :value="pet.images.map(image => image.image_url)" containerStyle="max-width: 500px; border:none;">
            <template #item="slotProps">
              <img :src="slotProps.item" :alt="slotProps.item.alt" style="width: 100%" />
            </template>
            <template #thumbnail="slotProps">
              <img class="max-w-32" :src="slotProps.item" :alt="slotProps.item.alt" />
            </template>
          </Galleria>
          </template>

        </Card>
        <div class="w-full h-fit">
          <Card class="w-full">
            <template #title>
              <div class="w-full flex justify-between px-6">
                <p class="text-2xl text-primary">{{ pet.name }}</p>
                <Tag
                  :severity="getTagColor(pet.adoption_status)"
                  :value="pet.adoption_status"
                ></Tag>
              </div>
            </template>
            <template #content>
              <div class="m-2">
                <div class="pl-4">
                  <p class="text-lg text-slate-700 dark:text-slate-300">About</p>
                  <PetDetailInfoRow left="Breed" :right="pet.breed" />
                  <PetDetailInfoRow left="Color" :right="pet.color" />
                  <PetDetailInfoRow left="Age" :right="pet.age" />
                  <PetDetailInfoRow left="Gender" :right="pet.gender" />
                  <PetDetailInfoRow left="Size" :right="pet.size" />
                </div>
              </div>
              <div class="w-full flex justify-center mt-6">
                <Button class="w-5/6" label="Ask a question" v-if="showAskBtn" @click="openChat()"></Button>
              </div>
              <div class="w-full flex justify-center mt-2 space-x-2">
                <Button v-if="isEmployee" label="Edit Pet" size="small" @click="openEditDialog" />
                <Button
                  v-if="isEmployee"
                  label="Delete Pet"
                  icon="pi pi-trash"
                  size="small"
                  class="delete-button p-button-danger"
                  @click="onDeleteClick"
                />
              </div>
            </template>
          </Card>
          <Card v-if="adoptionCenter" class="w-full">
            <template #title></template>
            <template #content>
              <div class="w-full flex justify-between px-6">
                <Avatar id="shelterImg" class="aspect-square" :image="adoptionCenter.profile_picture" size="xlarge" shape="circle"></Avatar>
                <div class="ml-2 grow">
                  <p id="shelterName" class="text-xl text-primary mb-2">{{ adoptionCenter.name }}</p>
                  <div>
                    <i class="pi pi-map-marker mr-2" />
                    <span>{{ adoptionCenter.address }}</span>
                  </div>
                </div>
              </div>
              <div class="flex justify-center mt-6">
                <Button as="router-link" :to="'/shelter/'+pet.center" class="w-5/6" label="View shelter" />
              </div>
              <div v-if="isLoggedIn" class="flex justify-center mt-4">
                <Button
                  class="w-5/6 favorite-button"
                  label="Favorite"
                  :icon="isFavorite ? 'pi pi-heart-fill' : 'pi pi-heart'"
                  :class="isFavorite ? 'favorite' : 'not-favorite'"
                  @click="toggleFavorite"
                />
              </div>
            </template>
          </Card>
        </div>
      </div>
      <Fieldset class="mt-2">
        <template #legend>
          <p class="text-2xl text-primary">Description</p>
        </template>
        <p class="whitespace-pre-wrap">{{ pet.description }}</p>
      </Fieldset>

      <Fieldset class="mt-2" v-if="pet.health || pet.compatibility || pet.personality">
        <template #legend>
          <p class="text-2xl text-primary">Detailed information</p>
        </template>
        <div v-if="pet.personality">
          <p class="text-xl text-primary mt-4">Personality:</p>
          <p class="whitespace-pre-wrap" id="Personality">{{ pet.personality }}</p>
        </div>
        <div v-if="pet.compatibility">
          <p class="text-xl text-primary mt-4">Compatibility:</p>
          <p class="whitespace-pre-wrap">{{ pet.compatibility }}</p>
        </div>
        <div v-if="pet.health">
          <p class="text-xl text-primary mt-4">Health:</p>
          <p class="whitespace-pre-wrap">{{ pet.health }}</p>
        </div>
      </Fieldset>
    </div>
  </div>
  <div v-else>
    <Message severity="error">Error loading pet details, pet doesn't exist!</Message>
  </div>
  <Dialog v-model:visible="visible" modal header="Edit Pet" :style="{ width: '25rem' }">
    <PetForm :shelter-id="pet.center" :pet="pet" @pet-updated="loadPetData" class="rounded-b" />
  </Dialog>

  <!-- Confirm Deletion Dialog -->
  <ConfirmationDialog
    v-model="showDeleteConfirm"
    title="Delete Pet"
    :message="'Are you sure you want to delete this pet?'"
    @confirm="confirmDeletion"
    @cancel="cancelDeletion"
  />
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router' // Import useRouter
import PetDetailInfoRow from '@/components/PetDetailInfoRow.vue'
import ShelterService from '@/services/shelterService.js'
import PetService from '@/services/petService.js'
import chatService from '@/services/chatService.js'
import userService from '@/services/userService.js'
import PetForm from '@/components/PetForm.vue'
import { useToast } from 'primevue'
import ConfirmationDialog from '@/components/ConfirmationDialog.vue' // Import ConfirmationDialog

const pet = ref(null)
const isFavorite = ref(false)
const adoptionCenter = ref(null)
const showAskBtn = ref(userService.token)
const isLoggedIn = ref(userService.isLoggedIn())
const favoritedPets = ref([])
const toast = useToast();
const isEmployee = ref(false)
const visible = ref(false)
const showDeleteConfirm = ref(false) // Ref for delete confirmation dialog
const route = useRoute()
const router = useRouter() // Initialize router

async function loadPetData() {
  try {
    let petId = -1;

    if (process.env.NODE_ENV === 'test') {
      petId = 1
    } else {
      petId = route.params.pet_id
    }

    const response = await PetService.getPetById(petId)
    pet.value = response.data
    await loadShelter()
    await checkIfEmployee()
  } catch (e) {
    console.error(e)
  }
  try {
    const pets = await userService.getFavoritedPets()
    if (pets)
      favoritedPets.value = pets;
      isFavorite.value = favoritedPets.value.some(favoritePet => favoritePet.pet_id === pet.value.pet_id);
  } catch (error) {
    console.error("Failed to check if favorite:", error);
  }
}

const toggleFavorite = async () => {
  isFavorite.value = !isFavorite.value;
  try {
    await PetService.favoritePet(pet.value.pet_id);
    toast.add({
      severity: 'success',
      summary: 'Success',
      detail: isFavorite.value ? 'Added to favorites' : 'Removed from favorites',
      life: 3000
    });
  } catch (error) {
    console.error("Failed to toggle favorite:", error);
    toast.add({
      severity: 'error',
      summary: 'Error',
      detail: 'Failed to toggle favorite',
      life: 3000
    });
  }
};

async function loadShelter() {
  try {
    const response = await ShelterService.getShelterById(pet.value.center)
    adoptionCenter.value = response.data
  } catch (e) {
    console.error(e)
  }
}

async function checkIfEmployee() {
  try {
    isEmployee.value = await ShelterService.isEmployee(pet.value.center)
  } catch (e) {
    console.error(e)
  }
}

function getTagColor(status) {
  status = status.toLowerCase()
  if (status === 'available') {
    return 'success'
  } else {
    return 'warning'
  }
}

async function openChat(){
  await chatService.openChat(adoptionCenter.value.center_id, null,"Hello, I have a question about " + pet.value.name+"\n");
}

function openEditDialog() {
  visible.value = true
}

function onDeleteClick() {
  showDeleteConfirm.value = true
}

async function confirmDeletion() {
  try {
    await PetService.deletePet(pet.value.pet_id)
    // After deletion, navigate to the shelter page
    router.push(`/shelter/${pet.value.center}`)
  } catch (error) {
    console.error('Error deleting pet:', error)
    // Optionally, show an error message to the user
  }
}

function cancelDeletion() {
  showDeleteConfirm.value = false
}

onMounted(loadPetData)
</script>

<style scoped>
.delete-button {
  background-color: #F87171 !important; /* Tailwind's red-400 */
  border: none !important;
}
</style>
