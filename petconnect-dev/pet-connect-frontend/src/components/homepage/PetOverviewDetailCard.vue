<template>
  <div class="rounded m-2 p-4 max-w-60 aspect-square relative">
    <div class="mb-4">
      <div class="relative mx-auto">
        <Image
          :src="props.pet.images[0]?.image_url ?? props.pet.images"
          imageClass="object-contain aspect-square"
          alt="Image"
          preview
        />
      </div>
    </div>

    <div class="cursor-pointer" @click="onCardClicked">
      <!-- Pet Info -->
      <div class="flex w-full flex-row justify-between">
        <div class="text-md font-semibold">Name:</div>
        {{ pet.name }}
      </div>
      <div class="flex w-full flex-row justify-between">
        <div class="text-md font-semibold">
          {{ pet.age ? 'Age:' : 'Available' }}
        </div>
        {{ pet.age ?? (pet.items?.length ?? 'N/A') }}
      </div>

      <div v-if="props.pet.images">
        <div class="flex w-full flex-row justify-between">
          <div class="text-md font-semibold">Breed:</div>
          {{ pet.breed }}
        </div>
        <div class="flex w-full flex-row justify-between">
          <div class="text-md font-semibold">Size:</div>
          {{ pet.size }}
        </div>
        <div class="flex w-full flex-row justify-between">
          <div class="text-md font-semibold">Color:</div>
          {{ pet.color }}
        </div>
        <div class="my-2 flex w-full flex-row justify-between">
          <div class="text-md font-semibold">Status:</div>
          <p
            :class="pet.adoption_status.toLowerCase() === 'available' ? 'text-green-500' : ''"
          >
            {{ pet.adoption_status }}
          </p>
        </div>
        <div class="flex w-full flex-row justify-between">
          <div class="text-md font-semibold">Ad placed on:</div>
          {{ getFormattedDate(pet.created_at) }}
        </div>
      </div>

      <!-- Buttons row -->
      <div class="flex flex-row items-center justify-between mt-4 space-x-2">
        <!-- Left side: Edit Pet Button -->
        <div>
          <Button
            v-if="isEmployee"
            label="Edit Pet"
            size="small"
            @click.stop="openEditDialog"
          />
        </div>

        <!-- Right side: Delete Pet Button -->
        <div>
          <Button
            v-if="isEmployee"
            label="Delete Pet"
            icon="pi pi-trash"
            size="small"
            class="delete-button p-button-danger"
            data-testid="delete-pet-button"
            @click.stop="onDeleteClick"
          />
        </div>
      </div>
    </div>

    <!-- Edit Pet Dialog -->
    <Dialog v-model:visible="visible" modal header="Edit Pet" :style="{ width: '25rem' }">
      <PetForm
        :shelter-id="props.pet.center"
        :pet="props.pet"
        @pet-updated="emit('pet-updated')" class="rounded-b" />
    </Dialog>

    <!-- Confirm Deletion Dialog -->
    <ConfirmationDialog
      v-model="showDeleteConfirm"
      title="Delete Pet"
      :message="`Are you sure you want to delete ${pet.name}?`"
      @confirm="confirmDeletion"
      @cancel="cancelDeletion"
    />
  </div>
</template>

<script setup>

import {ref} from 'vue'
import PetForm from '@/components/PetForm.vue'
import PetService from '@/services/petService.js'
import ConfirmationDialog from '@/components/ConfirmationDialog.vue'

const props = defineProps({
  pet: {
    type: Object,
    required: true,
  },
  isEmployee: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['cardClicked', 'pet-updated', 'pet-deleted'])

const visible = ref(false)
const showDeleteConfirm = ref(false) // controls the confirmation dialog

function onCardClicked() {
  emit('cardClicked', props.pet.pet_id)
}

function openEditDialog(event) {
  event.stopPropagation()
  visible.value = true
}

function getFormattedDate(date) {
  return new Date(date).toLocaleDateString()
}

function onDeleteClick() {
  showDeleteConfirm.value = true
}

async function confirmDeletion() {
  try {
    await PetService.deletePet(props.pet.pet_id)
    emit('pet-deleted', props.pet.pet_id)
  } catch (error) {
    console.error('Error deleting pet:', error)
  }
}

function cancelDeletion() {
  // No action needed on cancel
}
</script>

<style scoped>
.delete-button {
  background-color: #F87171 !important; /* Tailwind's red-400 */
  border: none !important;
}
</style>
