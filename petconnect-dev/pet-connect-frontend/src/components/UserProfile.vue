<template>
  <div class="layout-container flex flex-col lg:flex-row gap-4">
    <!-- Left Section -->
    <div class="left-section w-full lg:w-1/3">
      <Card>
        <template #header>
          <div class="header-center">
            <p class="font-bold text-lg"> {{ username }} </p>
            <p class="text-gray-400"> {{ email }} </p>
          </div>
        </template>
        <template #content>
          <div class="field">
            <label for="username">Username</label>
            <InputText id="username" v-model="username" :placeholder="`${username}`" class="w-full"
              :disabled="isDisabled" />
          </div>
          <div class="field">
            <label for="email">Email</label>
            <InputText id="email" v-model="email" :placeholder="`${email}`" class="w-full" :disabled="isDisabled" />
          </div>
          <div v-if="errorMessage" class="error-message">{{ errorMessage }}</div>
          <Button label="Edit" class="mt-4 w-1/4 submit-text-color button-text-color" @click="toggleEdit" />
          <Button v-if="!isDisabled" label="Save" class="mt-4 w-1/4 save-button float-right"
            @click="confirmSaveChanges" />
        </template>
      </Card>
    </div>

    <!-- Right Section with stacked cards -->
    <div class="card-container flex-1 flex flex-col gap-4">
      <Card class="w-full profile-card">
        <template #title>
          <p class="text-gray-400">Favorite pets</p>
        </template>
        <template #content>
          <div v-if="favoritedPets.length">
            <DataTable :value="favoritedPets" :responsiveLayout="'scroll'" class="mt-4" @row-click="goToPetDetail">
              <Column header="Image">
                <template #body="slotProps">
                  <Avatar :image="slotProps.data.images[0]?.image_url" size="xlarge" shape="square" />
                </template>
              </Column>
              <Column :sortable="true" field="name" header="Name"></Column>
              <Column :sortable="true" field="species" header="Species"></Column>
              <Column :sortable="true" field="age" header="Age"></Column>
              <Column :sortable="true" field="breed" header="Breed"></Column>
              <Column header="Adoption Status">
                <template #body="slotProps">
                  <Tag :value="slotProps.data.adoption_status" :severity="getTagColor(slotProps.data.adoption_status)" />
                </template>
              </Column>
            </DataTable>
          </div>
          <p v-else>You have not favorited a pet yet</p>
        </template>
      </Card>
      <UserChatManage  class="w-full profile-card" />
    </div>
    <Dialog header="Confirm Changes" v-model:visible="showConfirmDialog" modal>
      <p>This will log the user out of the current session.</p>
      <div class="dialog-footer">
        <Button label="No" icon="pi pi-times" class="p-button-text" @click="showConfirmDialog = false" />
        <Button label="Yes" icon="pi pi-check" class="p-button-text" @click="saveChanges" />
      </div>
    </Dialog>
  </div>
</template>

<script setup>
import userService from "@/services/userService";
import { ref } from "vue";
import router from '@/router/index.js';
import UserChatManage from '@/components/chat/UserChatManage.vue'

const username = ref('');
const email = ref('');
const isDisabled = ref(true);
const errorMessage = ref('');
const showConfirmDialog = ref(false);
const favoritedPets = ref([]);

const fetchUserData = async () => {
  username.value = userService.getUserName();
  email.value = userService.getEmail();
  try {
    const pets = await userService.getFavoritedPets();
    if (pets) favoritedPets.value = pets;
  } catch (error) {
    console.error("Failed to fetch favorite pets:", error);
  }
};

function getTagColor(adoptionStatus) {
  adoptionStatus = adoptionStatus.toLowerCase();
  if (adoptionStatus === 'available') {
    return 'success';
  } else {
    return 'warning';
  }
}

const toggleEdit = () => {
  isDisabled.value = !isDisabled.value;
};

const confirmSaveChanges = () => {
  showConfirmDialog.value = true;
};

const goToPetDetail = (petId) => {
  router.push('/pet-details/' + petId.data.pet_id);
};

const saveChanges = async () => {
  showConfirmDialog.value = false;
  const userData = {
    username: username.value,
    email: email.value,
  };

  const response = await userService.updateUser(userData);
  if (response.success) {
    if (await userService.logout()) {
      router.push('/login');
    } else {
      errorMessage.value = 'Failed to logout';
    }
  } else {
    errorMessage.value = response.error;
  }
};

fetchUserData();
</script>

<style scoped>
.layout-container {
  display: flex;
  flex-direction: column;
  gap: 20px;
  padding-left: 20px;
  padding-right: 20px;
}

@media (min-width: 1024px) {
  .layout-container {
    flex-direction: row;
  }
}

.left-section {
  display: flex;
  flex-direction: column;
  justify-content: stretch;
  /* Ensures the card stretches vertically */
}

.card-container {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.header-center {
  text-align: center;
  margin-top: 16px;
}

.profile-card {
  min-height: 16rem;
  max-height: 25rem;
  padding: 12px;
  overflow-y: scroll;
}

.button-text-color {
  color: #000;
}

.save-button {
  background-color: var(--p-green-400);
  border-color: green;
}

.error-message {
  color: red;
  margin-top: 10px;
}

.cursor-pointer {
  cursor: pointer;
  margin-bottom: 1rem;
}
</style>
