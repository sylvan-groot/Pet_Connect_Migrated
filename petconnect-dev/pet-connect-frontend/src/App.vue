<template>
  <Toast />
  <ConfirmDialog></ConfirmDialog>
  <ChatDialogue />
  <NavBar :roles="userRoles" />
  <RouterView />
</template>
<script setup>
import { RouterView } from 'vue-router'
import NavBar from '@/components/NavBar.vue'
import { ref } from 'vue'
import ChatDialogue from '@/components/chat/ChatDialogue.vue'

const userRoles = ref(['admin'])
</script>
<style scoped></style>
