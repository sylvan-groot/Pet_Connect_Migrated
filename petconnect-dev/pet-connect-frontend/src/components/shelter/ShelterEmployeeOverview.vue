<template>
  <Card class="mt-4" v-if="employees">
    <template #title><a class="text-lg text-primary">Manage employee's</a></template>
    <template #content>
      <DataTable
    v-if="employees"
    sortField="last_updated"
    :value="employees"
    tableStyle="min-width: 50rem"
  >
    <Column :sortable="true" field="username" header="User"></Column>
    <Column :sortable="true" field="created" header="Joined at">
      <template #body="{ data }">
        {{ new Date(data.created).toLocaleString() }}
      </template>
    </Column>
    <Column :sortable="true" field="is_owner" header="Role">
      <template #body="{ data }">
        <Badge
          :severity="data.is_owner ? 'success' : 'warning'"
          :value="data.is_owner ? 'Owner' : 'Employee'"
        />
      </template>
    </Column>
    <Column :sortable="true" field="approved" header="Join status">
      <template #body="{ data }">
          <Badge
            :severity="data.approved ? 'success' : 'danger'"
            :value="data.approved ? 'Approved' : 'Pending'"
          />
      </template>
    </Column>
    <Column header="actions" class="grow !text-end">
      <template #body="{ data }">
        <div class="flex gap-2 w-full">
          <Button v-if="data.approved === false" severity="primary" label="Approve" size="small" @click="changeEmployeeStatus(data,true)"></Button>
          <Button v-if="data.approved === false" severity="danger" label="Decline" size="small"  @click="changeEmployeeStatus(data,false)"></Button>
          <Button v-if="data.is_owner === false && data.approved" severity="danger" label="Transfer ownership" @click="transferOwnership(data)" size="small"></Button>
          <Button v-if="data.approved && !data.is_owner" severity="danger" label="Remove user" @click="removeUser(data)" size="small"></Button>

        </div>
      </template>
    </Column>
  </DataTable>
    </template>
  </Card>
</template>

<script setup>
import manageShelterService from '@/services/manageShelterService.js'
import { onMounted, ref } from 'vue'
import { useConfirm } from 'primevue/useconfirm'
import { useToast } from 'primevue/usetoast'

const props = defineProps({
  shelterId: {
    required: true,
  },
})

const employees = ref([])
const confirm = useConfirm();
const toast = useToast();

async function loadEmployees() {
  employees.value = await manageShelterService.getEmployees(props.shelterId)
}

function transferOwnership(employee) {
  confirm.require({
    message: `Are you sure you want to transfer ownership of this shelter? This is not reversible until the new owner transfer it back to you.`,
    header: 'Are you sure',
    icon: 'pi pi-exclamation-triangle',
    rejectProps: {
      label: 'Cancel',
      severity: 'secondary',
      outlined: true
    },
    acceptProps: {
      label: 'continue'
    },
    accept: async () => {
      const success = await manageShelterService.transferOwnership(employee.id)
      if (success) {
        toast.add({ severity: 'success', summary: 'Success', detail: 'Ownership has been transfered', life: 3000 });
      } else {
        toast.add({ severity: 'error', summary: 'Error', detail: 'Unable to transfer the ownership', life: 3000 });
      }
      await loadEmployees()
    },
  });
}

function removeUser(employee) {
  confirm.require({
    message: `Are you sure you want to delete this user?`,
    header: 'Confirmation',
    icon: 'pi pi-exclamation-triangle',
    rejectProps: {
      label: 'Cancel',
      severity: 'secondary',
      outlined: true
    },
    acceptProps: {
      label: 'continue'
    },
    accept: async () => {
      const success = await manageShelterService.deleteEmployee(employee.id)
      if (success) {
        toast.add({ severity: 'success', summary: 'Success', detail: 'User has been removed', life: 3000 });
      } else {
        toast.add({ severity: 'error', summary: 'Error', detail: 'Unable to remove this user', life: 3000 });
      }
      await loadEmployees()
    },
  });
}

function changeEmployeeStatus(employee, status) {
  confirm.require({
    message: `Are you sure you want to ${status ? 'approve' : 'decline'} this user?`,
    header: 'Confirmation',
    icon: 'pi pi-exclamation-triangle',
    rejectProps: {
      label: 'Cancel',
      severity: 'secondary',
      outlined: true
    },
    acceptProps: {
      label: 'continue'
    },
    accept: async () => {
      const success = await manageShelterService.changeEmployeeStatus(employee.id, status)
      if (success) {
        toast.add({ severity: 'success', summary: 'Success', detail: 'User status changed', life: 3000 });
      } else {
        toast.add({ severity: 'error', summary: 'Error', detail: 'Failed to change user status', life: 3000 });
      }
      await loadEmployees()
    },

  });
}

onMounted(loadEmployees)
</script>

<style scoped></style>
