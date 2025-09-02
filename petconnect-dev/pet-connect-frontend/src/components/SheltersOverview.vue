<template>
    <div class="table-container">
        <div class="table-header-container">
            <div>
                <h1 class="text-2xl font-semibold">Shelter Overview :</h1>
            </div>
            <div class="search-container">
                <div class="p-inputgroup">
                    <InputText placeholder="Search..." v-model="searchText" />
                    <Button class="search-button" icon="pi pi-search" @click="onSearch" />
                </div>
            </div>
        </div>
        <DataTable :value="shelters" paginator :rows="5" :rowsPerPageOptions="[5, 10, 20, 50]"
            tableStyle="min-width: 50rem"
            paginatorTemplate="RowsPerPageDropdown FirstPageLink PrevPageLink CurrentPageReport NextPageLink LastPageLink"
            currentPageReportTemplate="{first} to {last} of {totalRecords}" stripedRows responsiveLayout="scroll">
            <template #paginatorstart>
                <Button class="pi pi-refresh" @click="fetchShelters" type="button" text />
            </template>
            <template #paginatorend>
                <Button @click="comingSoon" type="button" icon="pi pi-download" text />
            </template>
            <Column sortable field="name" header="Name" style="width: 20%"></Column>
            <Column field="email" header="Email" style="width: 20%"></Column>
            <Column field="phone_number" header="Phone Number" style="width: 15%"></Column>
            <Column field="address" header="Address" style="width: 20%"></Column>
            <Column field="website" header="Website" style="width: 10%"></Column>
            <Column sortable field="status" header="Status" style="width: 10%">
                <template #body="slotProps">
                    <Tag :severity="statusTagSeverity(slotProps.data.status)" :value="slotProps.data.status">
                    </Tag>
                </template>
            </Column>
            <Column header="Actions" style="width: 15%">
                <template #body="slotProps">
                    <div  class="buttons-container">
                        <Button v-if="slotProps.data.status === 'pending'" label="Approve" icon="pi pi-check" class="p-button-success button"
                            @click="updateShelterStatus(slotProps.data.center_id, 'approved')">
                        </Button>
                        <Button v-if="slotProps.data.status === 'pending'" label="Decline" icon="pi pi-times" class="p-button-danger button"
                            @click="updateShelterStatus(slotProps.data.center_id, 'declined')">
                        </Button>
                    </div>
                </template>
            </Column>
        </DataTable>
    </div>
</template>

<script>
import { ref, onMounted } from "vue";
import { DataTable, Column, Button, Tag } from "primevue";
import axios from "axios";

export default {
    components: {
        DataTable,
        Column,
        Button,
        Tag,
    },
    data() {
        return {
            shelters: [],
            loading: true,
            searchText: "",
        };
    },
    methods: {
        async fetchShelters() {
            this.loading = true;
            try {
                const response = await axios.get("/api/shelters/");
                this.shelters = response.data;
            } catch (error) {
                console.error("Failed to fetch shelters:", error);
            } finally {
                this.loading = false;
            }
        },
        async updateShelterStatus(center_id, newStatus) {
            try {
                const response = await axios.post(`/api/shelters/${center_id}/set-status/`, { status: newStatus });
                if (response.status === 200) {
                    const shelter = this.shelters.find((s) => s.center_id === center_id);
                    if (shelter) {
                        shelter.status = newStatus;
                    }
                } else {
                    console.error("Failed to update shelter status:", response.statusText);
                }
            } catch (error) {
                console.error("Error updating shelter status:", error);
            }
        },
        statusTagSeverity(status) {
            switch (status) {
                case "approved":
                    return "success";
                case "declined":
                    return "danger";
                default:
                    return "warning";
            }
        },
        comingSoon() {
            alert("Coming Soon!");
        },
        onSearch() {
            alert("Coming Soon!");
        },
    },
    mounted() {
        this.fetchShelters();
    },
};
</script>

<style>
.table-container {
    padding: 50px;
}

.table-header-container {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 1rem;
}

.search-container {
    display: flex;
}

.search-button {
    margin-left: 10px;
}

.buttons-container{
    display: flex;
}

.button {
    margin: 5px;
}
</style>
