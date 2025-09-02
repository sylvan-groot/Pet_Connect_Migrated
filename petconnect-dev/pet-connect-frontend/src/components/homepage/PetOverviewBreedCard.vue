<template>
  <div
    class="rounded m-2 p-4 max-w-60 aspect-square"
  >
    <div class="mb-4">
      <div class="relative mx-auto">
        <Image
          :src="image[0] "
          imageClass="object-contain aspect-square"
          alt="Image"
          preview
        />
      </div>
    </div>
    <div class="cursor-pointer" @click="onCardClicked">
      <div class="flex w-full flex-row justify-between">
        <div class="text-md font-semibold">Breed:</div>
        {{ props.breed}}
      </div>
      <div class="flex w-full flex-row justify-between">
        <div class="text-md font-semibold">Available</div>
        {{ props.image.length }}
      </div>
    </div>
  </div>
</template>
<script setup>
const props = defineProps({
  image: {
    required: true,
  },
  breed: {
    required: true,
  },
})
const emits = defineEmits(['cardClicked'])

const onCardClicked = () => {
  emits('cardClicked', props.breed)
}

</script>
<style scoped></style>
