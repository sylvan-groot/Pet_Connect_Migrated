<script setup>
import axios from "axios";
</script>

<template>
  <h1 class="font-black text-xl md:text-3xl lg:text-5xl w-full text-center">
    Every Pet Deserves a Loving Home.
  </h1>
  <h1 class="mt-2 font-black text-xl md:text-3xl lg:text-5xl w-full text-center">
    <span class="adopt">Adopt</span>
    a Pet Today
  </h1>

  <h5 class="mt-4 md:text-lg text-sm text-center">
    Browse our available animals and learn more about the adoption process. Together, we can
    <span class="font-black">rescue, rehabilitate, and rehome pets in need.</span>
    Thank you for supporting our mission to bring joy to families through pet adoption.
  </h5>
</template>

<style lang="scss" scoped>
.adopt {
  color: var(--p-button-primary-background);
  @extend .font-black;
}

.font-black {
  font-weight: 600 !important;
}
</style>
