import axios from 'axios';
import userService from '@/services/userService.js'

class ShelterService {

  async registerShelter(shelterData) {
    // POST to /api/shelters/register
    const response = await axios.post('/api/shelters/register/', shelterData);
    return response.data;
  }

  async getShelterById(shelterId) {
    return await axios.get(`/api/shelters/${shelterId}`);
  }

  async getShelterCount() {
    return await axios.get(`/api/shelters/count`);
  }

  async getShelterAnimals(shelterId) {
    return await axios.get(`/api/shelters/${shelterId}/animals`);
  }

  async getShelterInviteCode(shelterId) {
    return await axios.get(`/api/shelters/${shelterId}/code`);
  }

  async isEmployee(shelterId) {
    try {
      const response = await axios.get(`/api/shelters/is-employee/${shelterId}`);
      return response.data.is_employee;
    }
    catch (error) {
      console.error(error);
      return false;
    }
  }

  async updateShelter(shelterId, shelterData) {
    return await axios.put(`/api/shelters/${shelterId}/edit/`, shelterData);
  }
}

export default new ShelterService();
