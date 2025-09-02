<template>
  <Card class="mt-4" v-if="id && isEmployee">
    <template #title>
      <p class="text-primary text-xl">Chats</p>
    </template>
    <template #content>
      <div v-if="!conversations || conversations.length <= 0">
        <p class="text-lg text-primary">No active chats</p>
      </div>
      <div v-else>
        <DataTable :value="conversations" tableStyle="min-width: 50rem">
          <Column :sortable="true" field="username" header="Chat with"></Column>
          <Column :sortable="true" field="created" header="Created at">
            <template #body="{ data }">
              {{ new Date(data.created).toLocaleString() }}
            </template>
          </Column>
          <Column :sortable="true" field="last_updated" header="Last updated">
            <template #body="{ data }">
              {{ new Date(data.last_updated).toLocaleString() }}
            </template>
          </Column>
          <Column
            :sortable="true"
            field="last_message_sender"
            header="Last message send by"
          ></Column>
          <Column header="actions" class="grow !text-end">
            <template #body="{ data }">
              <div class="flex gap-2 w-full">
                <Button
                  severity="primary"
                  label="Open chat"
                  size="small"
                  @click="openConvo(data)"
                ></Button>
                <Button
                  icon="pi pi-trash"
                  severity="danger"
                  v-tooltip.top="'Delete conversation'"
                  @click="confirm1(data)"
                />
              </div>
            </template>
          </Column>
        </DataTable>
      </div>
    </template>
  </Card>
</template>
<script setup>
import { onMounted, ref } from 'vue'
import chatService from '@/services/chatService.js'
import { useRoute } from 'vue-router'
import { useConfirm } from 'primevue/useconfirm'
import shelterService from '@/services/shelterService.js'

const conversations = ref([])
const id = ref(null)
const confirm = useConfirm()
const isEmployee = ref(false)

if (process.env.NODE_ENV === 'test') {
  id.value = 1
} else {
  let route = useRoute()
  id.value = route.params.id
}

async function loadConversations() {
  conversations.value = await chatService.getAllChatsFromShelter(id.value)
  isEmployee.value = await shelterService.isEmployee(id.value)
}

function openConvo(data) {
  chatService.openChat(null, data.id)
}

async function deleteConvo(data) {
  await chatService.deleteChat(data.id)
  await loadConversations()
}

const confirm1 = (data) => {
  confirm.require({
    message: 'Are you sure you want to delete this chat?',
    header: 'Are you sure',
    icon: 'pi pi-exclamation-triangle',
    rejectProps: {
      label: 'Cancel',
      severity: 'secondary',
      outlined: true,
    },
    acceptProps: {
      label: 'Delete',
      severity: 'danger',
    },
    accept: () => {
      deleteConvo(data)
    },
    reject: () => {},
  })
}

onMounted(loadConversations)
</script>

<style scoped>
:deep() {
  .p-datatable-column-sorted {
    background-color: transparent;
    color: inherit;
  }
}
</style>
