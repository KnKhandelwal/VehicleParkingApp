<template>
  <div>
    <AppHeader />
    <div class="container mt-4">
      <div v-if="message" :class="`alert ${messageType} alert-dismissible fade show`" role="alert">
        {{ message }}
        <button type="button" class="btn-close" @click="message = ''"></button>
      </div>

      <ul class="nav nav-tabs mb-3">
        <li class="nav-item">
          <a class="nav-link" :class="{ active: activeTab === 'booking' }" @click="activeTab = 'booking'">Book a Spot</a>
        </li>
        <li class="nav-item">
          <a class="nav-link" :class="{ active: activeTab === 'summary' }" @click="activeTab = 'summary'">Summary & History</a>
        </li>
      </ul>

      <div v-if="activeTab === 'booking'">
        <div v-if="activeReservation" class="card text-white bg-success mb-4">
          <div class="card-header">Your Active Reservation</div>
          <div class="card-body">
            <h5 class="card-title">You are parked at: {{ activeReservation.lot_name }}</h5>
            <p class="card-text">
              Spot Number: <strong>{{ activeReservation.spot_number }}</strong> | Parked At: <strong>{{ formatToIST(activeReservation.parked_at) }}</strong>
            </p>
            <button @click="releaseSpot" class="btn btn-light">Release Spot</button>
          </div>
        </div>

        <div v-else>
          <h3>Available Parking Lots</h3>
          <div v-if="lots.length > 0" class="list-group">
            <div v-for="lot in lots" :key="lot.id" class="list-group-item list-group-item-action d-flex justify-content-between align-items-center">
              <div>
                <h5 class="mb-1">{{ lot.name }}</h5>
                <p class="mb-1">{{ lot.address }}, {{ lot.pin_code }}</p>
                <small>Price: Rs.{{ lot.price_per_hour.toFixed(2) }}/hour</small>
              </div>
              <div>
                <span class="badge bg-primary rounded-pill me-3">{{ lot.available_spots }} spots available</span>
                <button @click="bookSpot(lot.id)" class="btn btn-primary">Book Spot</button>
              </div>
            </div>
          </div>
          <div v-else class="alert alert-info">
            No parking lots with available spots right now. Please check back later.
          </div>
        </div>
      </div>

      <div v-if="activeTab === 'summary'">
        <h3>Your Summary</h3>
        <div class="row mb-4">
          <div class="col-md-4"><div class="card text-center p-3"><div class="fs-5">Total Reservations</div><div class="fs-3 fw-bold">{{ summary.total_reservations }}</div></div></div>
          <div class="col-md-4"><div class="card text-center p-3"><div class="fs-5">Total Spent</div><div class="fs-3 fw-bold">Rs.{{ summary.total_spent }}</div></div></div>
          <div class="col-md-4"><div class="card text-center p-3"><div class="fs-5">Favorite Lot</div><div class="fs-3 fw-bold">{{ summary.most_used_lot }}</div></div></div>
        </div>

        <div class="d-flex justify-content-between align-items-center mb-3">
          <h3>Your Parking History</h3>
          <button @click="triggerExport" class="btn btn-secondary">Export as CSV</button>
        </div>
        <table class="table table-striped">
          <thead>
            <tr>
              <th>Lot Name</th>
              <th>Spot</th>
              <th>Parked At</th>
              <th>Left At</th>
              <th>Cost</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="res in history" :key="res.reservation_id">
              <td>{{ res.lot_name }}</td>
              <td>{{ res.spot_number }}</td>
              <td>{{ formatToIST(res.parked_at) }}</td>
              <td>{{ res.left_at !== 'Still Parked' ? formatToIST(res.left_at) : 'Still Parked' }}</td>
              <td>Rs.{{ res.cost ? res.cost.toFixed(2) : 'N/A' }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script>
import AppHeader from '../components/Header.vue';
import axios from 'axios';

export default {
  name: 'UserDashboard',
  components: {
    AppHeader,
  },
  data() {
    return {
      activeTab: 'booking',
      lots: [],
      history: [],
      activeReservation: null,
      summary: { total_reservations: 0, total_spent: 0, most_used_lot: 'N/A' },
      message: '',
      messageType: '',
    };
  },
  methods: {
    async fetchData() {
      try {
        const [reservationsRes, summaryRes] = await Promise.all([
            axios.get('/api/user/reservations'),
            axios.get('/api/user/summary')
        ]);
        this.history = reservationsRes.data;
        this.summary = summaryRes.data;
        this.activeReservation = this.history.find(r => r.left_at === 'Still Parked') || null;
        if (!this.activeReservation) {
          const lotsRes = await axios.get('/api/user/lots');
          this.lots = lotsRes.data;
        }
      } catch (err) {
        this.showMessage('Failed to load data from the server.', 'alert-danger');
      }
    },
    async bookSpot(lotId) {
      try {
        await axios.post('/api/user/book', { lot_id: lotId });
        this.showMessage('Spot booked successfully!', 'alert-success');
        this.fetchData();
      } catch (err) {
        this.showMessage(err.response?.data?.msg || 'Failed to book spot.', 'alert-danger');
      }
    },
    async releaseSpot() {
      try {
        const response = await axios.post('/api/user/release');
        this.showMessage(`Spot released! Your cost was Rs.${response.data.cost.toFixed(2)}`, 'alert-info');
        this.activeTab = 'summary';
        this.fetchData();
      } catch (err) {
        this.showMessage(err.response?.data?.msg || 'Failed to release spot.', 'alert-danger');
      }
    },
    async triggerExport() {
      try {
        const response = await axios.post('/api/user/export-csv');
        this.showMessage(response.data.msg, 'alert-info');
      } catch (err) {
        this.showMessage('Failed to start export.', 'alert-danger');
      }
    },
    showMessage(text, type) {
      this.message = text;
      this.messageType = type;
      setTimeout(() => {
        this.message = '';
      }, 5000);
    },
    formatToIST(dateString) {
      if (!dateString) return '';
      const date = new Date(dateString);
      date.setTime(date.getTime() + (5.5 * 60 * 60 * 1000));
      return date.toLocaleString('en-IN');
    }
  },
  mounted() {
    this.fetchData();
  },
};
</script>
