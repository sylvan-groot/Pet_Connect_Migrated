<template>
  <Dialog
    :visible="modelValue"
    @hide="onHide"
    :header="title"
    modal
    :closable="false"
    :style="{ width: '25rem' }"
  >
    <p>{{ message }}</p>
    <div class="flex gap-4 justify-end mt-4">
      <Button label="No" @click="onNo" />
      <Button label="Yes" class="p-button-danger" @click="onYes" />
    </div>
  </Dialog>
</template>

<script setup>

const props = defineProps({
  modelValue: {
    type: Boolean,
    default: false,
  },
  title: {
    type: String,
    default: 'Confirm',
  },
  message: {
    type: String,
    default: 'Are you sure?',
  },
})

const emit = defineEmits(['update:modelValue', 'confirm', 'cancel'])

function onNo() {
  emit('cancel')
  emit('update:modelValue', false)
}

function onYes() {
  emit('confirm')
  emit('update:modelValue', false)
}

function onHide() {
  // Fired if user clicks the backdrop or presses ESC
  emit('update:modelValue', false)
}
</script>
