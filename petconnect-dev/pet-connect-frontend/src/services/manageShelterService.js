import axios from 'axios';

class ManageShelterService {

  async getEmployees(shelter_id) {
    try {
      const response = await axios.get(`/api/shelters/manage/employees/${shelter_id}`);
      return response.data;
    } catch (error) {
      console.error('Error fetching employees:', error);
      return null;
    }
  }

  async changeEmployeeStatus(employee_id, approved) {
    try {
      const response = await axios.post(`/api/shelters/manage/employee/status/`, { "employee_id": employee_id,"approved":approved });
      return response.status === 200;
    }
    catch (error) {
      console.error('Error changing employee status:', error);
      return false;
    }
  }

  async deleteEmployee(id) {
    try {
      const response = await axios.delete(`/api/shelters/manage/employee/`+id+"/");
      return response.status === 200;
    }
    catch (error) {
      console.error('Error deleting employee status:', error);
      return false;
    }
  }

  async transferOwnership(id) {
    try {
      const response = await axios.get(`/api/shelters/manage/transfer/`+id);
      return response.status === 200;
    }
    catch (error) {
      console.error('Error deleting employee status:', error);
      return false;
    }
  }
}

export default new ManageShelterService();
