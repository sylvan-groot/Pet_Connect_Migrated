import { jwtDecode } from 'jwt-decode'
import axios from 'axios'
import { ref } from 'vue'
import petService from './petService';

class UserService {
  token = ref(localStorage.getItem("accessToken"));

  constructor() {
    if (UserService.instance) {
      return UserService.instance;
    }

    UserService.instance = this
  }

  async registerUser(userData) {
    try {
      await axios.post("/api/userdata/register/", userData);
      return { success: true };
    } catch (error) {
      const { response } = error;
      const errorMessage = response?.data?.error || "Unknown error occurred";
      return { success: false, error: errorMessage };
    }
  }

  async updateUser(userData) {
    try {
      await axios.put("/api/userdata/update/", userData);
      return { success: true };
    } catch (error) {
      const { response } = error;
      const errorMessage = response?.data?.error || "Unknown error occurred";
      return { success: false, error: errorMessage };
    }
  }

  async login(username, password) {
    try {
      const response = await axios.post("/api/token/", {
        "username": username,
        "password": password
      });

      // Save tokens in localStorage
      const { access, refresh } = response.data;
      localStorage.setItem("accessToken", access);
      localStorage.setItem("refreshToken", refresh);
      this.token.value = access;

      return true;
    } catch (error) {
      console.error('Login failed:', error);
      return false;
    }
  }

  async logout() {
    try {
      await axios.post('/api/userdata/logout/', {
        refresh_token: localStorage.getItem('refreshToken'),
      })
      return true
    } catch (error) {
      console.error('Logout failed, refresh token is invalid', error)
      return false
    } finally {
      localStorage.removeItem('accessToken')
      localStorage.removeItem('refreshToken')
      this.token.value = null
    }
  }

  isLoggedIn() {
    return this.token.value != null;
  }

  getUserName() {
    if (!this.isLoggedIn()) return null;

    const decoded = jwtDecode(this.token.value);
    return decoded.username || null;
  }

  getEmail() {
    if (!this.isLoggedIn()) return null;

    const decoded = jwtDecode(this.token.value);
    return decoded.email || null;
  }

  getUserId() {
    if (!this.isLoggedIn()) return null;

    const decoded = jwtDecode(this.token.value);
    return decoded.user_id || null;
  }

  async getFavoritedPets() {
    if (!this.isLoggedIn()) return null;

    try {
      const response = await axios.get('/api/favorites/get-favorites/');
      const petDetails = [];

      for (const favorite of response.data) {
        const pet = await petService.getPetById(favorite.pet_id);
        petDetails.push(pet.data);
      }
      return petDetails;
    } catch (error) {
      console.error('Error fetching favorites:', error);
      return null;
    }
  }

  async getUserBelongsToShelter() {
    if (!this.isLoggedIn()) return null;

    try {
      const response = await axios.get(`/api/shelters/is-user-in-shelter/`);
      return response.data.shelter_id;
    } catch (error) {
      console.error('Error fetching shelter ID:', error);
      return null;
    }
  }

  async joinShelter(code) {
   try {
     if (!this.isLoggedIn()) return false;
      await axios.get('/api/shelters/manage/join/'+code);
   }
    catch (error) {
      return error.response.data.error;
    }
  }
}

const userService = new UserService();
export default userService;
