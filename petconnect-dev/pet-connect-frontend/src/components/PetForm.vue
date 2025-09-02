<template>
  <Card>
    <template #content>
      <form @submit.prevent="submitPetForm" class="flex flex-col space-y-4 p-4 rounded">
        <InputText v-model="pet.name" placeholder="Name" required />
        <InputText v-model="pet.species" placeholder="Species" required />
        <InputText v-model="pet.breed" placeholder="Breed" required/>
        <InputText v-model="pet.age" type="number" placeholder="Age" required/>
        <Select v-model="pet.gender" placeholder="Select gender" required :options="genderChoices"></Select>
        <Select v-model="pet.size" placeholder="Select size" :options="sizeChoices" required></Select>
        <InputText v-model="pet.color" placeholder="Color" required/>
        <Select v-model="pet.adoption_status" :options="adoptionStatusChoices" placeholder="Select adoption status" required></Select>
        <InputText v-model="pet.weight" type="number" placeholder="Weight" required/>
        <Textarea rows="3" v-model="pet.description" placeholder="Description" />
        <Textarea rows="3" v-model="pet.compatibility" placeholder="Compatibility" />
        <Textarea rows="3" v-model="pet.health" placeholder="Health" />
        <Textarea rows="3" v-model="pet.personality" placeholder="Personality" />

        <!-- File Input for Images -->
        <div>
          <label for="images">Upload Images</label>
          <input type="file" id="images" multiple @change="handleFileUpload" accept="image/*" />
        </div>

        <div v-if="errorMessage" class="text-red-500">{{ errorMessage }}</div>
        <div v-if="successMessage" class="text-green-500">{{ successMessage }}</div>
        <Button type="submit" class="p-2">{{ isEditMode ? 'Update Pet' : 'Create Pet' }}</Button>
      </form>
    </template>
  </Card>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import axios from 'axios'
import PetService from '@/services/petService'
import InputText from 'primevue/inputtext'
import Select from 'primevue/select'
import Textarea from 'primevue/textarea'
import Button from 'primevue/button'
import Card from 'primevue/card'

const emit = defineEmits(['pet-created', 'pet-updated'])
const props = defineProps({
  shelterId: {
    required: true,
  },
  pet: {
    type: Object,
    default: () => null,
  },
})

const pet = ref({
  name: '',
  species: '',
  breed: '',
  age: '',
  gender: '',
  size: '',
  color: '',
  adoption_status: '',
  description: '',
  center: props.shelterId,
  compatibility: '',
  health: '',
  personality: '',
  weight: '',
})

// Store uploaded files
const images = ref([])

const sizeChoices = ref(['Small', 'Medium', 'Large', 'Extra Large'])
const genderChoices = ref(['Male', 'Female', 'Unknown'])
const adoptionStatusChoices = ref(['Available', 'Pending', 'Adopted'])

const errorMessage = ref('')
const successMessage = ref('')

// Handle images uploads
const handleFileUpload = (event) => {
  images.value = Array.from(event.target.files)
}

const isEditMode = computed(() => !!props.pet)

watch(() => props.pet, (newPet) => {
  if (newPet) {
    pet.value = { ...newPet } // Ensure reactivity
  }
}, { immediate: true })

const submitPetForm = () => {
  if (isEditMode.value) {
    updatePet()
  } else {
    createPet()
  }
}

const preparePetFormData = () => {
  const formData = new FormData();

  // Append pet fields
  Object.keys(pet.value).forEach((key) => {
    if (key !== 'images') {
      formData.append(key, pet.value[key]);
    }
  });

  // Append images
  images.value.forEach((file) => {
    formData.append('images', file);
  });

  return formData;
};

const createPet = () => {
  const formData = preparePetFormData();

  axios
    .post('/api/pets/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    .then((response) => {
      emit('pet-created');
      pet.value = resetPetForm();
      errorMessage.value = '';
      successMessage.value = 'Pet created successfully!';
    })
    .catch((error) => {
      handleError(error);
    });
};

const updatePet = () => {
  const formData = preparePetFormData();

  axios
    .put(`/api/pets/${pet.value.pet_id}/edit/`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    .then((response) => {
      emit('pet-updated');
      errorMessage.value = '';
      successMessage.value = 'Pet updated successfully!';
    })
    .catch((error) => {
      handleError(error);
    });
};


const resetPetForm = () => ({
  name: '',
  species: '',
  breed: '',
  age: '',
  gender: '',
  size: '',
  color: '',
  adoption_status: '',
  description: '',
  photo_url: '',
  center: '',
  compatibility: '',
  health: '',
  personality: '',
  weight: '',
})

const handleError = (error) => {
  successMessage.value = '';
  if (error.response && error.response.data) {
    if (error.response.status === 400) {
      const errorDetails = Object.values(error.response.data)
        .flat()
        .map((message) => {
          // Convert message to string and trim at first occurrence of `'`
          const messageString = message.toString();
          const trimmedMessage = messageString.includes("'")
            ? messageString.split("'")[1] // Extract text after first single quote
            : messageString; // Fallback if no single quote is found
          return trimmedMessage;
        })
        .join('. ');
      errorMessage.value = `Please correct the following errors: ${errorDetails}`;
    } else if (error.response.status === 404) {
      errorMessage.value = 'The requested resource could not be found.';
    } else if (error.response.status === 500) {
      errorMessage.value = 'A server error occurred. Please try again later.';
    } else {
      errorMessage.value = `Unexpected error: ${error.response.status}. Please try again.`;
    }
  } else {
    errorMessage.value = 'An error occurred. Please check your connection and try again.';
  }
};
</script>

<style scoped>
:deep() {
  .p-card-body {
    padding: 0 !important;
  }
}
</style>
