<template>
  <div class="w-full flex mt-2">
    <a class="font-semibold w-1/2">{{ props.left }}</a>
    <a class="text-slate-700 dark:text-slate-300 grow">{{ props.right }}</a>
  </div>
</template>
<script setup>
const props = defineProps({
  left: {
    required: true,
  },
  right: {
    required: true,
  },
})
</script>
