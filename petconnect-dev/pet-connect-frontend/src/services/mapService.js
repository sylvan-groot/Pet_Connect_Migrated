import axios from 'axios'

class MapService {
  async getAddressToCoordinates(address) {
    return await axios.get(
      `https://nominatim.openstreetmap.org/search.php?q=${encodeURIComponent(address)}&polygon_geojson=1&format=jsonv2`
    );

  }
}
export default new MapService();
