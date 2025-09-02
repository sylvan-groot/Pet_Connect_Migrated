<template>
  <Menubar
    ref="menuBar"
    class="w-full border-0 bg-transparent justify-between"
    :model="routerLinks"
  >
    <template #start>
      <img class="cursor-pointer" @click="gotoHome()" width="40" :src="logo" alt="" />
    </template>
    <template #item="{ item }">
      <Button
        v-if="isAllowedToSee(item) && !item.subMenu"
        as="router-link"
        :label="item.label"
        :to="item.route"
        plain
        text
      />
      <!-- TieredMenu for Admin -->
      <TieredMenu
        v-if="isAllowedToSee(item) && item.subMenu"
        :model="item.subMenu"
        popup
        ref="adminMenu"
        class="admin-menu"
      />
      <Button
        v-if="isAllowedToSee(item) && item.subMenu"
        @click="$refs.adminMenu.toggle($event)"
        label="Admin"
        class="admin-menu-trigger"
      />
    </template>
    <template #end>
    <div v-if="isLoggedIn">
      <Button
        label="Welcome, {{ username }}"
        icon="pi pi-user"
        class="mr-2"
        @click="toggle"
        text
        plain
        >Welcome, {{ username }}
      </Button>
      <div>
        <TieredMenu ref="menu" id="overlay_tmenu" :model="userMenuItems" popup>
          <template #item="{ item, props }">
            <div v-if="(item.mustBeLoggedIn && isLoggedIn && shelter_id) || !item.mustBeLoggedIn">
            <a
              v-ripple
              v-bind="props.action"
              @click.prevent="item.action ? item.action() : navigate(item.route)"
            >
              <span class="ml-2">{{ item.label }}</span>
            </a>
            </div>
          </template>
        </TieredMenu>
      </div>
    </div>

    <div v-else>
      <Button
        class="bg-transparent text-black dark:text-white"
        severity="secondary"
        label="Sign in"
        as="router-link"
        to="/login"
      ></Button>
    </div>
    </template>

  </Menubar>
</template>

<script setup>
import { ref, watch, onMounted } from 'vue';
import logo from '@/assets/logo.svg';
import router from '@/router/index.js';
import userService from '@/services/userService';

const menu = ref();
const isLoggedIn = ref(userService.isLoggedIn());
const username = ref(isLoggedIn.value ? userService.getUserName() : '');
const shelter_id = ref(null);

const userMenuItems = ref([
  { label: 'Profile', route: '/profile' },
  {label: 'My shelter', action: gotoShelter,mustBeLoggedIn:true},
  { label: 'Logout', route: '', action: logout },
]);

const routerLinks = ref([
  {
    label: 'Home',
    route: '/',
  },
  {
    label: 'Pets',
    route: '/animals',
  },
  {
    label: 'Shelters',
    route: '/endUser-shelters',
  },
]);

const props = defineProps({
  roles: {
    required: true,
  },
});

function isAllowedToSee(item) {
  if (!item.roles) return true;
  return item.roles.some((role) => props.roles.includes(role));
}

function gotoHome() {
  router.push('/');
}

async function logout() {
  if (await userService.logout()) {
    isLoggedIn.value = false;
    username.value = '';
    shelter_id.value = null; // Reset shelter_id on logout
    router.push('/login');
  }
}

const toggle = (event) => {
  menu.value.toggle(event);
};

function navigate(route) {
  if (route === '') {
    logout();
  } else {
    router.push(route);
  }
}

// Fetch and set shelter_id after login
async function fetchShelterId() {
  if (isLoggedIn.value) {
    shelter_id.value = await userService.getUserBelongsToShelter();
  } else {
    shelter_id.value = null;
  }
}

function gotoShelter() {
  router.push('/shelter/' + shelter_id.value);
}

watch(
  () => userService.token.value,
  async (newToken) => {
    isLoggedIn.value = userService.isLoggedIn();
    username.value = isLoggedIn.value ? userService.getUserName() : '';
    await fetchShelterId();
  }
);

// Fetch shelter_id on component mount
onMounted(async () => {
  await fetchShelterId();
});
</script>


<style>
.admin-dropdown {
  min-width: 200px;
}
</style>
