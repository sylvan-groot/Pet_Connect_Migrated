import axios from 'axios';

class PetService {
  async getPetById(petId) {
    return await axios.get(`/api/pets/${petId}`);
  }

  async searchPets(searchParams) {
    return await axios.post(`/api/pets/search/`, searchParams);
  }

  async filterPets(filterParams) {
    return await axios.get(`/api/pets/filter/`, { params: filterParams });
  }

  async getBreedPets(breedName) {
    return await axios.get(`/api/pets/breeds/${breedName}`);
  }

  async getPetCount() {
    return await axios.get(`/api/pets/count`);
  }

  async editPet(petId, petData) {
    return await axios.put(`/api/pets/${petId}/edit/`, petData);
  }

  async favoritePet(petId) {
    return await axios.put(`/api/pets/favorite/`+petId);
  }

  async deletePet(petId) {
    return await axios.delete(`/api/pets/${petId}/delete/`);
  }
}



export default new PetService();
