<template>
  <Button
    v-if="isEmployee"
    label="Add new animal"
    size="small"
    @click="visible = true"
  />

  <Dialog v-model:visible="visible" modal header="Add new animal" :style="{ width: '25rem' }">
    <petForm :shelter-id="props.shelterId" @pet-created="emit('onPetCreated')" class="rounded-b" />
  </Dialog>
</template>
<script setup>
import shelterService from '@/services/shelterService.js'
import { onMounted, ref } from 'vue'
import PetForm from '@/components/PetForm.vue'

const visible = ref(false);
const isEmployee = ref(false);
const emit = defineEmits(['onPetCreated'])

const props = defineProps({
  shelterId: {
    required: true,
  },
});

onMounted( async  () => {
  isEmployee.value = await shelterService.isEmployee(props.shelterId)
});
</script>
<style scoped></style>
