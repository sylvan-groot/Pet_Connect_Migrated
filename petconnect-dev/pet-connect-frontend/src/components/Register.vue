<template>
  <div class="login-register-card">
    <Card class="custom-card">
      <template #title>
        <div class="custom-header">Register</div>
      </template>
      <template #content>
        <form @submit.prevent="handleRegister">
          <!-- User Registration Fields -->
          <div class="field">
            <label for="name">Name</label>
            <InputText
              name="username"
              type="text"
              id="name"
              v-model="name"
              placeholder="Enter your name"
              class="w-full"
              required
            />
          </div>
          <div class="field">
            <label for="email">Email</label>
            <InputText
              id="email"
              v-model="email"
              @input="validateLoginEmail"
              placeholder="Enter your email"
              class="w-full"
              required
            />
            <small v-if="emailError" class="p-error">{{ emailError }}</small>
          </div>
          <div class="field">
            <label for="password">Password</label>
            <Password
              id="password"
              v-model="password"
              placeholder="Enter your password"
              class="w-full password-border"
              inputClass="w-full"
              :style="{ border: 'none' }"
              :inputStyle="{ border: 'none' }"
              toggleMask
            />
          </div>
          <div class="field">
            <label for="confirmPassword">Confirm Password</label>
            <Password
              id="confirmPassword"
              v-model="confirmPassword"
              placeholder="Repeat your password"
              class="w-full password-border"
              inputClass="w-full"
              :style="{ border: 'none' }"
              :inputStyle="{ border: 'none' }"
              :feedback="false"
              toggleMask
            />
            <small v-if="passwordMismatch" class="p-error">Passwords do not match </small>
            <small v-if="dataAlreadyExists" class="p-error">{{ dataAlreadyExists }}</small>
          </div>

          <!-- Toggle for Shelter Owner Registration -->
          <div class="field-checkbox mt-3">
            <label>
              <input type="checkbox" v-model="isShelterOwner" />
              Register as a Shelter Owner
            </label>
          </div>

          <!-- If shelter owner is checked, show extra fields -->
          <div v-if="isShelterOwner" class="shelter-form mt-4">
            <div class="field">
              <label for="shelterName">Shelter Name</label>
              <InputText
                id="shelterName"
                v-model="shelterData.name"
                placeholder="Enter Shelter Name"
                class="w-full"
                required
              />
            </div>
            <div class="field">
              <label for="shelterEmail">Shelter Email</label>
              <InputText
                id="shelterEmail"
                v-model="shelterData.email"
                @input="validateShelterEmail"
                placeholder="Enter Shelter Email"
                class="w-full"
                required
              />
              <small v-if="shelterEmailError" class="p-error">{{ shelterEmailError }}</small>
            </div>
            <div class="field">
              <label for="shelterPhone">Shelter Phone Number</label>
              <InputMask
                id="phone"
                v-model="shelterData.phone_number"
                mask="99-99999999"
                placeholder="Enter your phone number (Optional)"
                class="w-full"
              />
            </div>
            <div class="field">
              <label for="shelterAddress">Address</label>
              <InputText
                id="shelterAddress"
                v-model="shelterData.address"
                placeholder="Enter Shelter Address"
                class="w-full"
                required
              />
            </div>
            <div class="field">
              <label for="shelterDescription">Description</label>
              <Textarea
                id="shelterDescription"
                v-model="shelterData.description"
                placeholder="Describe the shelter"
                class="w-full"
              />
            </div>
            <div class="field">
              <label for="shelterWebsite">Website (must be https)</label>
              <InputText
                id="shelterWebsite"
                v-model="shelterData.website"
                placeholder="https://example.com"
                class="w-full"
              />
            </div>
            <div class="field">
              <label for="shelterPicture">Profile Picture URL</label>
              <InputText
                id="shelterPicture"
                v-model="shelterData.profile_picture"
                placeholder="Enter Profile Picture URL"
                class="w-full"
              />
            </div>
          </div>

          <Button
            label="Register"
            type="submit"
            class="mt-3 w-full submit-text-color"
            :disabled="isButtonDisabled"
          />
          <Button
            label="Already have an account?"
            class="p-button-link forgot-password"
            as="router-link"
            to="/login"
          />
        </form>
      </template>
    </Card>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { InputText, Textarea, InputMask, Password, Button, Card } from 'primevue'
import userService from '@/services/userService'
import shelterService from '@/services/shelterService'

const router = useRouter()
const name = ref('')
const email = ref('')
const password = ref('')
const confirmPassword = ref('')
const emailError = ref('')
const dataAlreadyExists = ref('')
const isShelterOwner = ref(false)
const shelterEmailError = ref('')
const shelterData = ref({
  name: '',
  email: '',
  phone_number: '',
  address: '',
  description: '',
  website: '',
  profile_picture: '',
})

const passwordMismatch = computed(() => {
  return password.value && confirmPassword.value && password.value !== confirmPassword.value
})

const isButtonDisabled = computed(() => {
  if (
    !name.value ||
    !email.value ||
    !validateEmailRegex(email.value) ||
    !password.value ||
    !confirmPassword.value ||
    passwordMismatch.value
  ) {
    return true
  }
  if (isShelterOwner.value) {
    if (
      !shelterData.value.name ||
      !shelterData.value.email ||
      !shelterData.value.address ||
      !shelterData.value.website
    ) {
      return true
    }
  }
  return false
})

const validateEmailRegex = (mail) => {
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  return emailRegex.test(mail)
}
const validateLoginEmail = () => {
  if (!validateEmailRegex(email.value)) {
    emailError.value = 'Please enter a valid email address'
  } else {
    emailError.value = ''
  }
}

const validateShelterEmail = () => {
  if (!validateEmailRegex(shelterData.value.email)) {
    shelterEmailError.value = 'Please enter a valid email address'
  } else {
    shelterEmailError.value = ''
  }
}

const handleRegister = async () => {
  if (isButtonDisabled.value) return

  const userData = {
    username: name.value,
    email: email.value,
    password: password.value,
  }

  const createdUser = await userService.registerUser(userData)
  if (!createdUser.success) {
    dataAlreadyExists.value = createdUser.error
    return
  }

  if(!isShelterOwner.value) {
    await router.push('/login')
    return
  }
  
  await userService.login(email.value, password.value)

  if (isShelterOwner.value) {
    const shelterPayload = {
      owner: createdUser.id,
      name: shelterData.value.name,
      email: shelterData.value.email,
      phone_number: shelterData.value.phone_number,
      address: shelterData.value.address,
      description: shelterData.value.description,
      website: shelterData.value.website,
      profile_picture: shelterData.value.profile_picture,
    }
    const response = await shelterService.registerShelter(shelterPayload)
    await router.push('/shelter/' + response.center_id)
  }
}
</script>

<style scoped>
.p-error {
  color: red;
  font-size: 0.85rem;
}

.p-inputtext {
  border-bottom-left-radius: 0px;
  border-bottom-right-radius: 0px;
  border-top: transparent;
  border-left: transparent;
  border-right: transparent;
}
</style>
