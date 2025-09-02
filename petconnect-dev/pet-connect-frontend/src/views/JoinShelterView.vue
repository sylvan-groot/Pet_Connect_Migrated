
<template>

</template>

<script setup>
import { useRoute } from 'vue-router'
import { onMounted, } from 'vue'
import userService from '@/services/userService.js'
import router from '@/router/index.js'
import { useToast } from 'primevue/usetoast'
let code = null;
const toast = useToast();

if (process.env.NODE_ENV === 'test') {
  code= 1
} else {
  const route = useRoute()
  code = route.params.code
}

onMounted(async () => {
  if(!userService.isLoggedIn())
  {
    router.push({ path: '/login', query: { redirect: `/shelter/join/${code}` } })
    return;
  }
  const error = await userService.joinShelter(code,toast);

  await router.push('/')
  if(error)
    toast.add({ severity: 'error', summary: 'Unable to join this shelter', detail: error, life: 5000 });
  else
    toast.add({ severity: 'success', summary: 'Request has been send to the shelter owner', detail: 'Please wait until your request is approved by the owner.', life: 5000 });
})

</script>




<style scoped>

</style>
