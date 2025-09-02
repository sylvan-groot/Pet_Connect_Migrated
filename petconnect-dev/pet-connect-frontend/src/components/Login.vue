<template>
  <div class="login-register-card">
    <Card class="custom-card">
      <template #title>
        <div class="custom-header">Login</div>
      </template>
      <template #content>
        <form @submit.prevent="loginUser">
          <div class="field">
            <label for="email_or_username">Email or Username</label>
            <InputText
              id="email_or_username"
              v-model="email_or_username"
              placeholder="Enter your email/username"
              class="w-full"
            />
          </div>
          <div class="field">
            <label for="password">Password</label>
            <Password
              id="password"
              v-model="userPassword"
              placeholder="Enter your password"
              class="w-full password-border"
              inputClass="w-full"
              :style="{ border: 'none' }"
              :inputStyle="{ border: 'none' }"
              toggleMask
              :feedback="false"
            />
          </div>
          <div class="options-row">
            <div class="stay-logged-in">
              <Checkbox v-model="stayLoggedIn" id="stayLoggedIn" binary />
              <label for="stayLoggedIn" class="ml-2">Stay logged in</label>
            </div>
            <!-- <Button label="Forgot Password?" class="p-button-link forgot-password" /> -->
          </div>
          <div v-if="errorMessage" class="error-message">{{ errorMessage }}</div>
          <Button label="Login" type="submit" class="mt-3 w-full submit-text-color" />
          <Button
            label="Create an account"
            class="p-button-link forgot-password"
            as="router-link"
            to="/register"
          />
        </form>
      </template>
    </Card>
  </div>
</template>
<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import userService from '@/services/userService'

const email_or_username = ref('')
const userPassword = ref('')
const stayLoggedIn = ref(false)
const errorMessage = ref('')

const router = useRouter()

const loginUser = async () => {
  const success = await userService.login(email_or_username.value, userPassword.value)
  const redirect = router.currentRoute.value.query.redirect

  if (success && redirect) {
    await router.push(redirect)
    return
  }

  if (success) {
    await router.push('/profile')
  } else {
    errorMessage.value = 'Invalid username or password.'
  }
}
</script>
<style scoped>
.p-inputtext {
  border-bottom-left-radius: 0px;
  border-bottom-right-radius: 0px;
  border-top: transparent;
  border-left: transparent;
  border-right: transparent;
}

.error-message {
  color: red;
  margin-top: 10px;
}

.success-message {
  color: green;
  margin-top: 10px;
}
</style>
