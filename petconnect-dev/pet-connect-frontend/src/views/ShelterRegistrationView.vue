<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import ShelterForm from '@/components/ShelterForm.vue'
import ShelterLoginForm from '@/components/ShelterLoginForm.vue'

const showLoginForm = ref(false)
const router = useRouter()

function handleLoginSuccess() {
  // Redirect to homepage after successful login
  router.push('/')
}
</script>

<template>
  <div class="w-full max-w-md mx-auto p-4">
    <Card class="custom-card w-full">
      <template #title>
        <div class="custom-header text-center">
          <span v-if="!showLoginForm">Register as a Shelter</span>
          <span v-else>Login as a Shelter</span>
        </div>
      </template>

      <template #content>
        <div v-if="!showLoginForm" class="flex flex-col space-y-4">
          <ShelterForm />
          <Button
            label="Login as shelter"
            class="p-button-link forgot-password w-full text-center"
            @click="showLoginForm = true"
          />
        </div>

        <div v-else class="flex flex-col space-y-4">
          <ShelterLoginForm @login-success="handleLoginSuccess" />
          <Button
            label="Back to register"
            class="p-button-link forgot-password w-full text-center"
            @click="showLoginForm = false"
          />
        </div>
      </template>
    </Card>
  </div>
</template>

