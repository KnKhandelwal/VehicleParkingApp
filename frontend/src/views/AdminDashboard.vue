<template>
  <div>
    <AppHeader />
    <div class="container-fluid mt-4 px-4">
      <h2 class="mb-3">Welcome, Admin</h2>

      <div v-if="message" :class="`alert ${messageType} alert-dismissible fade show`" role="alert">
        {{ message }}
        <button type="button" class="btn-close" @click="message = ''"></button>
      </div>

      <ul class="nav nav-tabs">
        <li class="nav-item"><a class="nav-link" :class="{ active: activeTab === 'home' }" @click="activeTab = 'home'">Home</a></li>
        <li class="nav-item"><a class="nav-link" :class="{ active: activeTab === 'users' }" @click="activeTab = 'users'">Users</a></li>
        <li class="nav-item"><a class="nav-link" :class="{ active: activeTab === 'summary' }" @click="activeTab = 'summary'">Summary</a></li>
      </ul>

      <div class="tab-content pt-3">
        <div v-if="activeTab === 'home'">
          <button class="btn btn-primary mb-3" data-bs-toggle="modal" data-bs-target="#createLotModal">
            Create New Lot
          </button>
          <div v-for="lot in lots" :key="lot.id" class="card shadow-sm mb-4">
            <div class="card-header d-flex justify-content-between align-items-center">
              <h5>{{ lot.name }} - {{ lot.address }}</h5>
              <div>
                <button class="btn btn-sm btn-outline-secondary me-2" @click="selectLotForEdit(lot)" data-bs-toggle="modal" data-bs-target="#editLotModal">Edit</button>
                <button class="btn btn-sm btn-outline-danger" @click="deleteLot(lot.id)">Delete</button>
              </div>
            </div>
            <div class="card-body">
              <div class="d-flex flex-wrap gap-2">
                <div v-for="spot in lot.spots" :key="spot.spot_id"
                     @click="showSpotDetails(spot)"
                     class="spot-box"
                     :class="{'spot-occupied': spot.status === 'Occupied', 'spot-available': spot.status === 'Available'}"
                     data-bs-toggle="modal" 
                     data-bs-target="#spotDetailModal">
                  {{ spot.spot_number }}
                </div>
              </div>
            </div>
          </div>
        </div>

        <div v-if="activeTab === 'users'">
           <div class="card shadow-sm">
            <div class="card-header"><h5>Registered Users</h5></div>
            <div class="card-body">
              <table class="table">
                <thead><tr><th>ID</th><th>Username</th><th>Email</th></tr></thead>
                <tbody>
                  <tr v-for="user in users" :key="user.id">
                    <td>{{ user.id }}</td><td>{{ user.username }}</td><td>{{ user.email }}</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>

        <div v-if="activeTab === 'summary'">
          <div class="row">
            <div class="col-lg-3 col-md-6"><div class="card text-center p-3 mb-3"><div class="fs-4">Total Revenue</div><div class="fs-2 fw-bold">Rs.{{ summary.total_revenue }}</div></div></div>
            <div class="col-lg-3 col-md-6"><div class="card text-center p-3 mb-3"><div class="fs-4">Total Lots</div><div class="fs-2 fw-bold">{{ summary.total_lots }}</div></div></div>
            <div class="col-lg-3 col-md-6"><div class="card text-center p-3 mb-3 bg-danger text-white"><div class="fs-4">Occupied Spots</div><div class="fs-2 fw-bold">{{ summary.total_occupied_spots }}</div></div></div>
            <div class="col-lg-3 col-md-6"><div class="card text-center p-3 mb-3 bg-success text-white"><div class="fs-4">Available Spots</div><div class="fs-2 fw-bold">{{ summary.total_available_spots }}</div></div></div>
          </div>
          <div class="row">
            <div class="col-md-8">
              <div class="card shadow-sm mt-4">
                <div class="card-header"><h5>Revenue by Parking Lot</h5></div>
                <div class="card-body">
                  <Bar v-if="revenueChartData.labels.length" :data="revenueChartData" :options="chartOptions" />
                </div>
              </div>
            </div>
            <div class="col-md-4">
              <div class="card shadow-sm mt-4">
                <div class="card-header"><h5>Overall Occupancy ({{ summary.occupancy_rate }}%)</h5></div>
                <div class="card-body">
                   <Pie v-if="occupancyChartData.labels.length" :data="occupancyChartData" :options="chartOptions" />
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="modal fade" id="createLotModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header"><h5 class="modal-title">Create a New Parking Lot</h5><button type="button" class="btn-close" data-bs-dismiss="modal"></button></div>
          <div class="modal-body">
            <form @submit.prevent="createLot">
              <div class="mb-3"><label class="form-label">Lot Name</label><input v-model="newLot.name" type="text" class="form-control" required /></div>
              <div class="mb-3"><label class="form-label">Address</label><input v-model="newLot.address" type="text" class="form-control" required /></div>
              <div class="mb-3"><label class="form-label">Pin Code</label><input v-model="newLot.pin_code" type="text" class="form-control" required /></div>
              <div class="mb-3"><label class="form-label">Price Per Hour</label><input v-model.number="newLot.price_per_hour" type="number" step="0.01" class="form-control" required /></div>
              <div class="mb-3"><label class="form-label">Number of Spots</label><input v-model.number="newLot.number_of_spots" type="number" class="form-control" required /></div>
              <div class="modal-footer">
                <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
                <button type="submit" class="btn btn-primary">Create Lot</button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>

    <div class="modal fade" id="editLotModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header"><h5 class="modal-title">Edit Parking Lot</h5><button type="button" class="btn-close" data-bs-dismiss="modal"></button></div>
          <div class="modal-body">
            <form @submit.prevent="updateLot" v-if="selectedLotForEdit">
              <div class="mb-3"><label class="form-label">Lot Name</label><input v-model="selectedLotForEdit.name" type="text" class="form-control" required /></div>
              <div class="mb-3"><label class="form-label">Address</label><input v-model="selectedLotForEdit.address" type="text" class="form-control" required /></div>
              <div class="mb-3"><label class="form-label">Pin Code</label><input v-model="selectedLotForEdit.pin_code" type="text" class="form-control" required /></div>
              <div class="mb-3"><label class="form-label">Price Per Hour</label><input v-model.number="selectedLotForEdit.price_per_hour" type="number" step="0.01" class="form-control" required /></div>
              <div class="modal-footer">
                <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
                <button type="submit" class="btn btn-primary">Save Changes</button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>

    <div class="modal fade" id="spotDetailModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header"><h5 class="modal-title">Spot Details</h5><button type="button" class="btn-close" data-bs-dismiss="modal"></button></div>
          <div class="modal-body">
            <div v-if="selectedSpotDetails">
              <p><strong>Spot Number:</strong> {{ selectedSpotDetails.spot_number }}</p>
              <p><strong>Status:</strong> {{ selectedSpotDetails.parked_by_user ? 'Occupied' : 'Available' }}</p>
              <div v-if="selectedSpotDetails.parked_by_user">
                <hr><p><strong>Parked By:</strong> {{ selectedSpotDetails.parked_by_user }}</p><p><strong>Parked At:</strong> {{ formatToIST(selectedSpotDetails.parked_at) }}</p><p><strong>Estimated Cost:</strong> Rs.{{ selectedSpotDetails.estimated_cost.toFixed(2) }}</p>
              </div>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
            <button v-if="selectedSpot?.status === 'Available'" @click="deleteSpot" class="btn btn-danger">Delete Spot</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import AppHeader from '../components/Header.vue';
import axios from 'axios';
import { Modal } from 'bootstrap';
import { Bar, Pie } from 'vue-chartjs';
import { Chart as ChartJS, Title, Tooltip, Legend, BarElement, CategoryScale, LinearScale, ArcElement } from 'chart.js';

ChartJS.register(Title, Tooltip, Legend, BarElement, CategoryScale, LinearScale, ArcElement);

export default {
  name: 'AdminDashboard',
  components: { AppHeader, Bar, Pie },
  data() {
    return {
      activeTab: 'home',
      lots: [],
      users: [],
      summary: { total_revenue: 0, total_occupied_spots: 0, total_available_spots: 0, total_lots: 0, occupancy_rate: 0, revenue_by_lot: [] },
      selectedLotForEdit: null,
      selectedSpot: null,
      selectedSpotDetails: null,
      newLot: { name: '', address: '', pin_code: '', price_per_hour: 0, number_of_spots: 10 },
      message: '',
      messageType: '',
      createLotModal: null,
      editLotModal: null,
      spotDetailModal: null,
      revenueChartData: { labels: [], datasets: [] },
      occupancyChartData: { labels: [], datasets: [] },
      chartOptions: { responsive: true, maintainAspectRatio: false },
    };
  },
  methods: {
    async fetchLotsWithSpots() {
      try {
        const lotsRes = await axios.get('/api/admin/lots');
        const lotsData = lotsRes.data;
        const spotPromises = lotsData.map(lot => axios.get(`/api/admin/lots/${lot.id}/spots`));
        const spotsResponses = await Promise.all(spotPromises);
        this.lots = lotsData.map((lot, index) => ({ ...lot, spots: spotsResponses[index].data }));
      } catch (err) { console.error(err); }
    },
    async fetchUsers() {
      try {
        const usersRes = await axios.get('/api/admin/users');
        this.users = usersRes.data;
      } catch (err) { console.error(err); }
    },
    async showSpotDetails(spot) {
      this.selectedSpot = spot;
      this.selectedSpotDetails = null;
      if (spot.status === 'Occupied') {
        try {
          const detailsRes = await axios.get(`/api/admin/spots/${spot.spot_id}`);
          this.selectedSpotDetails = detailsRes.data;
        } catch (err) { console.error(err); }
      } else {
        this.selectedSpotDetails = { spot_number: spot.spot_number, status: 'Available' };
      }
    },
    async createLot() {
      try {
        const response = await axios.post('/api/admin/lots', this.newLot);
        this.showMessage(response.data.msg, 'alert-success');
        this.resetForm();
        this.fetchLotsWithSpots();
        this.createLotModal.hide();
      } catch (err) {
        this.showMessage(err.response?.data?.msg || 'Failed to create lot.', 'alert-danger');
      }
    },
    selectLotForEdit(lot) {
      this.selectedLotForEdit = { ...lot };
    },
    async updateLot() {
      if (!this.selectedLotForEdit) return;
      try {
        const lotData = this.selectedLotForEdit;
        await axios.put(`/api/admin/lots/${lotData.id}`, lotData);
        this.showMessage('Lot updated successfully!', 'alert-success');
        this.editLotModal.hide();
        this.fetchLotsWithSpots();
      } catch (err) {
        this.showMessage(err.response?.data?.msg || 'Failed to update lot.', 'alert-danger');
      }
    },
    async deleteLot(lotId) {
      if (confirm('Are you sure you want to delete this parking lot and all its spots?')) {
        try {
          await axios.delete(`/api/admin/lots/${lotId}`);
          this.showMessage('Lot deleted successfully.', 'alert-info');
          this.fetchLotsWithSpots();
        } catch (err) {
          this.showMessage(err.response?.data?.msg || 'Failed to delete lot.', 'alert-danger');
        }
      }
    },
    async deleteSpot() {
      if (!this.selectedSpot) return;
      try {
        await axios.delete(`/api/admin/spots/${this.selectedSpot.spot_id}`);
        this.showMessage(`Spot ${this.selectedSpot.spot_number} has been deleted.`, 'alert-info');
        this.spotDetailModal.hide();
        this.fetchLotsWithSpots();
      } catch (err) {
        this.showMessage(err.response?.data?.msg || 'Failed to delete spot.', 'alert-danger');
      }
    },
    resetForm() {
      this.newLot = { name: '', address: '', pin_code: '', price_per_hour: 0, number_of_spots: 10 };
    },
    showMessage(text, type) {
      this.message = text;
      this.messageType = type;
      setTimeout(() => { this.message = ''; }, 5000);
    },
    async fetchSummary() {
        try {
            const response = await axios.get('/api/admin/summary');
            this.summary = response.data;
            
            this.revenueChartData = {
                labels: this.summary.revenue_by_lot.map(item => item.lot_name),
                datasets: [{
                    label: 'Revenue (Rs.)',
                    backgroundColor: '#0d6efd',
                    data: this.summary.revenue_by_lot.map(item => item.revenue)
                }]
            };

            this.occupancyChartData = {
                labels: ['Occupied', 'Available'],
                datasets: [{
                    backgroundColor: ['#dc3545', '#198754'],
                    data: [this.summary.total_occupied_spots, this.summary.total_available_spots]
                }]
            };

        } catch(err) { console.error(err); }
    },
    formatToIST(dateString) {
        if (!dateString) return '';
        const date = new Date(dateString);
        
        date.setTime(date.getTime() + (5.5 * 60 * 60 * 1000));
        
        return date.toLocaleString('en-IN');
    }
  },
  mounted() {
    this.fetchLotsWithSpots();
    this.fetchUsers();
    this.fetchSummary();
    this.$nextTick(() => {
      this.createLotModal = new Modal(document.getElementById('createLotModal'));
      this.editLotModal = new Modal(document.getElementById('editLotModal'));
      this.spotDetailModal = new Modal(document.getElementById('spotDetailModal'));
    });
  },
};
</script>

<style scoped>
.spot-box {
  border: 1px solid #ccc;
  padding: 15px;
  width: 60px;
  height: 60px;
  text-align: center;
  font-weight: bold;
  border-radius: 5px;
  cursor: pointer;
  display: flex;
  justify-content: center;
  align-items: center;
}
.spot-available {
  background-color: #d1e7dd;
  color: #0f5132;
}
.spot-occupied {
  background-color: #f8d7da;
  color: #842029;
}
</style>