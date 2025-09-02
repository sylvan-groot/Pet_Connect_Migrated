<template>
  <ShelterEmployeeOverview :shelterId="id"></ShelterEmployeeOverview>
  <Card class="mt-4" v-if="inviteUrl">
    <template #content>
      <div class="w-full flex flex-row items-center gap-2">
        <div class="flex flex-row items-center mr-4">
          <p class="text-xl mr-2">Invitation code</p>
          <i
            class="pi pi-question-circle text-primary"
            v-tooltip.top="
              'Share this link with other employees to invite them to join this shelter and manage animals and chats'
            "
          ></i>
        </div>
        <IconField class="grow">
          <InputText class="w-full" v-model="inviteUrl" disabled />
          <InputIcon
            v-tooltip.top="'Copy invite url'"
            class="pi pi-copy cursor-pointer"
            @click="copyCode()"
          />
        </IconField>
      </div>
    </template>
  </Card>
</template>

<script setup>
import shelterService from '@/services/shelterService.js'
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { useToast } from 'primevue/usetoast'
import ShelterEmployeeOverview from '@/components/shelter/ShelterEmployeeOverview.vue'

const toast = useToast()

let code = null
const id = ref(null)
const inviteUrl = ref(null)
if (process.env.NODE_ENV === 'test') {
  id.value = 1
} else {
  let route = useRoute()
  id.value = route.params.id
}

function generateInviteUrl() {
  return `${window.location.origin}/shelter/join/${code}`
}

function copyCode() {
  navigator.clipboard.writeText(inviteUrl.value)
  toast.add({
    severity: 'success',
    summary: 'Link copied',
    detail: 'Link copied successfully',
    life: 3000,
  })
}

async function generateCode() {
  code = (await shelterService.getShelterInviteCode(id.value)).data
  inviteUrl.value = generateInviteUrl()
}

onMounted(generateCode)
</script>

<style scoped></style>
