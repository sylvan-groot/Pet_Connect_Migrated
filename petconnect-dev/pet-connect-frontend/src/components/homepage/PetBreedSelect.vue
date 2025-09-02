<template>
  <div v-if="animals && animals.length">
    <Button
      :class="props.buttonStyle"
      :label="props.buttonLabel?props.buttonLabel:'Pets'"
      icon="pi pi-th-large"
      @click="toggle"
      aria-haspopup="true"
      aria-controls="overlay_tmenu"
      text
      plain
    />
    <TieredMenu ref="menu" id="overlay_tmenu" :model="animals" popup class="p-tieredmenu-mobile">
      <template #item="{ item, props,hasSubmenu }">
        <a @click="onClick(item,hasSubmenu)" v-ripple class="flex items-center" v-bind="props.action">
          <span class="ml-2">{{ item.label }}</span>
          <i v-if="hasSubmenu" class="pi pi-angle-right ml-auto"></i>
        </a>
      </template>
    </TieredMenu>
  </div>
</template>
<script setup>
import { onMounted, ref } from 'vue'
import axios from 'axios'

const menu = ref()
const animals = ref(null)
const emit = defineEmits(['onSelect'])
const props = defineProps({
  buttonStyle: {
    required: false,
  },
  buttonLabel: {
    required: false,
  },
  prefixOptions: {
    required: false,
  },
})

const toggle = (event) => {
  menu.value.toggle(event)
}

function onClick(item, hasSubmenu) {
    emit('onSelect', item,hasSubmenu)
}

onMounted(async () => {
  try {
    const response = await axios.get('/api/pets/species-breeds')
    animals.value = response.data
    if(props.prefixOptions){
      animals.value.unshift(props.prefixOptions)
    }

  } catch (error) {
    console.error(error)
  }
})
</script>
<style scoped></style>
