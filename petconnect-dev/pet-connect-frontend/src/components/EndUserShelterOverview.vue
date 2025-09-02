<template>
    <h1 class="text-2xl font-semibold text">Our Shelters :</h1>
    <div class="cards-container">
        <Card class="card home-card" v-for="shelter in shelters" :key="shelter.id"
            style="width: 25rem; overflow: hidden">
            <template #header>
                <img :alt="shelter.name" :src="getImagePath(shelter.profile_picture)"
                    style="width: 100%; height: 200px; object-fit: cover;" />
            </template>
            <template #title>{{ shelter.name }}</template>
            <template #subtitle>{{ shelter.address }}</template>
            <template #content>
                <p class="m-0">{{ shelter.description || 'No description available.' }}</p>
            </template>
            <template #footer>
                <div class="flex gap-4 mt-1">
                    <Button as="router-link" :to="'/shelter/' + shelter.center_id" id="shelter-button" label="Details"
                        class="w-full" />
                </div>
            </template>
        </Card>
    </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { Card, Button } from "primevue";
import axios from "axios";

// Reactive data
const shelters = ref([]);

// Fetch shelters from API
const fetchShelters = async () => {
    try {
        const response = await axios.get("/api/shelters/get-approved/");
        shelters.value = response.data;
    } catch (error) {
        console.error("Failed to fetch shelters:", error);
    }
};

// Resolve image paths
const getImagePath = (imagePath) => {
    try {
        return new URL(imagePath, import.meta.url).href;
    } catch {
        return 'no image available';
    }
};

// Lifecycle hook
onMounted(fetchShelters);

</script>

<style scoped>
.cards-container {
    margin: 40px;
    display: flex;
    flex-wrap: wrap;
    gap: 2rem;
    justify-content: center;
}

.text {
    margin: 20px;
}

:deep() {

    .home-card .p-card-content {
        flex-grow: 1;
    }

    .home-card .p-card-body {
        height: 100% !important;
    }

}
</style>
