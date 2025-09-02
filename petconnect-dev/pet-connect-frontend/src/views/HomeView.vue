<template>
  <Image src="homepage.png"></Image>
  <div class="flex justify-center w-full flex-col items-center mt-6">
    <Card class="w-full mx-2 md:w-2/3 md:mx-0 sm:mt-[-400px] mt-[-25px]">
      <template #content>
        <HomepageText />
      </template>
    </Card>
    <div class="grid md:grid-cols-2 grid-cols-1 gap-4 w-full mx-2 md:w-2/3 mt-4">
      <Card class="flex home-card">
        <template #title
          ><p class="text-xl text-primary">Discover Your Perfect Companion!</p></template
        >
        <template #content>
          <p class="text-lg whitespace-pre-line">
            We currently have <strong class="text-primary">{{pets}}</strong> animals waiting for a loving home.<br /><br />
            Browse our available pets and find your match today. Each adoption helps rescue,
            rehabilitate, and rehome pets in need.<br /><br />
            Thank you for supporting our mission. Together, we can make a difference!
          </p>
        </template>
        <template #footer>
          <div class="flex w-full justify-center">
            <Button  as="router-link" to="/animals" label="Browse Pets" class="w-4/5 mt-6" />
          </div>
        </template>
      </Card>
      <Card class="flex home-card">
        <template #title
          ><p class="text-xl text-primary">
            Join Our Mission to Help Pets Find Loving Homes
          </p></template
        >
        <template #content>
          <p class="text-lg whitespace-pre-line h-full flex-grow">
            We’re proud to have <strong class="text-primary">{{shelters}}</strong> shelters working together to help
            pets find loving homes.<br /><br />
            If you own a shelter, apply today to join our network. Together, we can provide more
            pets with a better future.
          </p>
        </template>
        <template #footer>
          <div class="flex w-full justify-center">
            <Button as="router-link" to="/register" label="Register now" class="w-4/5 mt-6" />
          </div>
        </template>
      </Card>
    </div>
  </div>
</template>

<script setup>
import HomepageText from '@/components/homepage/HomepageText.vue'
import { onMounted, ref } from 'vue'
import ShelterService from '@/services/shelterService.js'
import PetService from '@/services/petService.js'

const shelters = ref(0);
const pets = ref(0);

async function fetchShelters() {
  const response = await ShelterService.getShelterCount();
  shelters.value = response.data;
}

async function fetchPets() {
  const response = await PetService.getPetCount();
  pets.value = response.data;
}
onMounted(() => {
  fetchShelters();
  fetchPets();
});
</script>

<style scoped>
:deep() {
  .home-card .p-card-body {
    height: 100% !important;
  }

  .home-card .p-card-content {
    flex-grow: 1;
  }

  .home-card .p-card-footer {
    margin-top: auto; /* Push footer to the bottom */
  }
}
</style>
