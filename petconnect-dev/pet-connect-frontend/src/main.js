import './assets/base.css'
import 'primeicons/primeicons.css'

import { createApp } from 'vue'
import App from './App.vue'
import router from './router'

import PrimeVue from 'primevue/config'
import Aura from '@primevue/themes/aura'
import './index.css'
import { definePreset } from '@primevue/themes'

const app = createApp(App)

import axios from "axios";
import { ConfirmationService, ToastService } from 'primevue'

axios.defaults.baseURL = import.meta.env.VITE_APP_BACKEND_URL || "http://localhost:8000/";

axios.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("accessToken");
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// intercept response and if 401 show nice warning in logs else if not 404 or created show error
axios.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    if(!error.response){
      console.error(error);
    }
    else if (error.response.status === 401) {
      console.warn(error.response.config.url + " is not authorized");
    } else if (error.response.status >=300) {
      console.error(error);
    }
    return Promise.reject(error);
  }
);

const petConnectTheme = definePreset(Aura, {
  primitive:{
    slate: {
      50: '#f8fafc',
      100: '#f1f5f9',
      200: '#e2e8f0',
      300: '#cbd5e1',
      400: '#94a3b8',
      500: '#64748b',
      600: '#475569',
      700: '#0f172a', // was #334155, but on light theme makes text gray
      800: '#1e293b',
      900: '#0f172a',
      950: '#020617'
    },
  },
  semantic: {
    primary: {
      50:  '#FFAA33',
      100: '#FFAA33',
      200: '#FFAA33',
      300: '#FFAA33',
      400: '#FFAA33',
      500: '#FFAA33',
      600: '#FFAA33',
      700: '#FFAA33',
      800: '#FFAA33',
      900: '#FFAA33',
    },
  },
})
app.use(ConfirmationService);
app.use(ToastService);
app.use(router)
app.use(PrimeVue, {
  theme: {
    preset: petConnectTheme,
    options: {
      darkModeSelector: 'system',
      cssLayer: {
        name: 'primevue',
        order: 'tailwind-base, primevue, tailwind-utilities',
      },
    },
  },
})
app.mount('#app')
