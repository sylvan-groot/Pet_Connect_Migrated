<template>
  <form @submit.prevent="submitShelterForm" class="flex flex-col space-y-4 p-4 rounded w-full">
    <InputText class="w-full" v-model="shelter.name" placeholder="Shelter Name" required />
    <InputText class="w-full" v-model="shelter.email" type="email" placeholder="Email" required />
    <Password class="w-full" v-model="shelter.password" placeholder="Password" v-if="!isEditMode" required toggle-mask />
    <Password class="w-full" v-model="shelter.confirmPassword" placeholder="Confirm Password" v-if="!isEditMode" required toggle-mask />

    <div class="field">
      <label for="shelterPhone">Shelter Phone Number</label>
      <InputMask
        id="phone"
        v-model="shelter.phone_number"
        mask="99-99999999"
        placeholder="Enter your phone number (Optional)"
        class="w-full"
      />
    </div>

    <InputText class="w-full" v-model="shelter.address" placeholder="Address" required/>
    <Textarea class="w-full" v-model="shelter.description" placeholder="Description" rows="3"/>
    <InputText class="w-full" v-model="shelter.website" placeholder="Website"/>
    <InputText class="w-full" v-model="shelter.profile_picture" placeholder="Profile Picture URL"/>

    <div v-if="websiteError" class="text-red-500">{{ websiteError }}</div>
    <div v-if="errorMessage" class="text-red-500">{{ errorMessage }}</div>
    <div v-if="successMessage" class="text-green-500">{{ successMessage }}</div>
    <Button type="submit" class="text-white p-2 w-full">{{ isEditMode ? 'Update Shelter' : 'Register' }}</Button>
  </form>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import axios from 'axios'
import InputText from 'primevue/inputtext'
import Textarea from 'primevue/textarea'
import Password from 'primevue/password'
import Button from 'primevue/button'
import InputMask from 'primevue/inputmask'
import shelterService from '@/services/shelterService.js'

const emit = defineEmits(['shelter-updated'])

const props = defineProps({
  shelter: {
    type: Object,
    default: () => null,
  },
})

const shelter = ref({
  name: '',
  email: '',
  password: '',
  confirmPassword: '',
  phone_number: '',
  address: '',
  description: '',
  website: '',
  profile_picture: '',
})

const phoneMask = '\\0\\6 99999999' // Ensures phone number matches 06 12345678 format

const errorMessage = ref('')
const successMessage = ref('')
const websiteError = ref('')

const isEditMode = computed(() => !!props.shelter)

watch(() => props.shelter, (newShelter) => {
  if (newShelter) {
    shelter.value = { ...newShelter } // Ensure reactivity
  }
}, { immediate: true })

const isValidHttpsUrl = (url) => {
  try {
    const parsedUrl = new URL(url)
    return parsedUrl.protocol === 'https:'
  } catch (e) {
    return false
  }
}

const submitShelterForm = () => {
  if (isEditMode.value) {
    updateShelter()
  } else {
    registerShelter()
  }
}

const registerShelter = () => {
  // Reset website error
  websiteError.value = ''

  // Validate passwords match
  if (shelter.value.password !== shelter.value.confirmPassword) {
    errorMessage.value = 'Passwords do not match.'
    successMessage.value = ''
    return
  }

  // Validate website URL if provided
  if (shelter.value.website) {
    if (!isValidHttpsUrl(shelter.value.website)) {
      websiteError.value = 'Website URL must start with https://'
      errorMessage.value = ''
      return
    }
  }

  // Prepare data
  const data = {
    name: shelter.value.name,
    email: shelter.value.email,
    password: shelter.value.password,
    phone_number: shelter.value.phone_number,
    address: shelter.value.address,
    description: shelter.value.description,
    website: shelter.value.website,
    profile_picture: shelter.value.profile_picture,
  }

  axios
    .post('/api/shelters/register/', data)
    .then(() => {
      successMessage.value = 'Shelter registered successfully! Awaiting approval.'
      errorMessage.value = ''
      websiteError.value = ''
      // Reset form
      shelter.value = {
        name: '',
        email: '',
        password: '',
        confirmPassword: '',
        phone_number: '',
        address: '',
        description: '',
        website: '',
        profile_picture: '',
      }
    })
    .catch((error) => {
      successMessage.value = ''
      if (error.response && error.response.status === 400 && error.response.data) {
        const allErrors = Object.values(error.response.data).flat().join(' ')
        errorMessage.value = allErrors
      } else {
        errorMessage.value = 'An error occurred. Please try again.'
      }
    })
}

const updateShelter = () => {
  websiteError.value = ''
  // Validate website URL if provided
  if (shelter.value.website) {
    if (!isValidHttpsUrl(shelter.value.website)) {
      websiteError.value = 'Website URL must start with https://'
      errorMessage.value = ''
      return
    }
  }

  // Prepare data
  const data = {
    name: shelter.value.name,
    email: shelter.value.email,
    phone_number: shelter.value.phone_number,
    address: shelter.value.address,
    description: shelter.value.description,
    website: shelter.value.website,
    profile_picture: shelter.value.profile_picture,
  }

  shelterService.updateShelter(shelter.value.center_id, data)
    .then(() => {
      successMessage.value = 'Shelter updated successfully!'
      errorMessage.value = ''
      websiteError.value = ''
      emit('shelter-updated')
    })
    .catch((error) => {
      successMessage.value = ''
      if (error.response && error.response.status === 400 && error.response.data) {
        const allErrors = Object.values(error.response.data).flat().join(' ')
        errorMessage.value = allErrors
      } else {
        errorMessage.value = 'An error occurred. Please try again.'
      }
    })  
   
}
</script>

<style scoped>
</style>
