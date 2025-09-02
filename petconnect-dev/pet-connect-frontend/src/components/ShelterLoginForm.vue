<template>
  <form @submit.prevent="loginShelter" class="flex flex-col space-y-4 p-4 rounded w-full">
    <InputText class="w-full" v-model="email_or_username" type="email" placeholder="Email" required />
    <Password class="w-full" v-model="password" placeholder="Password" required toggle-mask />

    <div v-if="errorMessage" class="text-red-500">{{ errorMessage }}</div>
    <div v-if="successMessage" class="text-green-500">{{ successMessage }}</div>
    <Button type="submit" class="text-white p-2 w-full">Login</Button>
  </form>
</template>


<script setup>
import {ref} from 'vue'
import axios from 'axios'
import InputText from 'primevue/inputtext'
import Password from 'primevue/password'
import Button from 'primevue/button'

const emit = defineEmits(['login-success'])

const email_or_username = ref('')
const password = ref('')

const errorMessage = ref('')
const successMessage = ref('')

const loginShelter = () => {
  const data = {
    email_or_username: email_or_username.value,
    password: password.value,
  }

  axios.post('/api/shelters/login/', data)
    .then(() => {
      successMessage.value = 'Login successful!'
      errorMessage.value = ''
      email_or_username.value = ''
      password.value = ''
      emit('login-success')
    })
    .catch((error) => {
      successMessage.value = ''
      if (error.response && error.response.data) {
        errorMessage.value = error.response.data.error || 'An error occurred. Please try again.'
      } else {
        errorMessage.value = 'An error occurred. Please try again.'
      }
    })
}
</script>
