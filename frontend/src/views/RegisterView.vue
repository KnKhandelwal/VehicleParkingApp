<template>
  <div class="container mt-5">
    <div class="row justify-content-center">
      <div class="col-md-6 col-lg-4">
        <div class="card shadow-sm">
          <div class="card-body">
            <h3 class="card-title text-center mb-4">Create Account</h3>

            <form @submit.prevent="handleRegister">
              <div class="mb-3">
                <label for="username" class="form-label">Username</label>
                <input
                  type="text"
                  class="form-control"
                  id="username"
                  v-model="username"
                  required
                />
              </div>

              <div class="mb-3">
                <label for="email" class="form-label">Email address</label>
                <input
                  type="email"
                  class="form-control"
                  id="email"
                  v-model="email"
                  required
                />
              </div>

              <div class="mb-3">
                <label for="password" class="form-label">Password</label>
                <input
                  type="password"
                  class="form-control"
                  id="password"
                  v-model="password"
                  required
                />
              </div>

              <div v-if="error" class="alert alert-danger p-2">
                {{ error }}
              </div>
              
              <div v-if="successMessage" class="alert alert-success p-2">
                {{ successMessage }}
              </div>

              <div class="d-grid">
                <button type="submit" class="btn btn-primary">Register</button>
              </div>
            </form>

            <div class="text-center mt-3">
              <p>
                Already have an account?
                <router-link to="/">Login here</router-link>
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'RegisterView',
  data() {
    return {
      username: '',
      email: '',
      password: '',
      error: null,
      successMessage: '',
    };
  },
  methods: {
    async handleRegister() {
      this.error = null;
      this.successMessage = '';

      try {
        await axios.post('/api/auth/register', {
          username: this.username,
          email: this.email,
          password: this.password,
        });

        this.successMessage = 'Registration successful! Redirecting to login...';
        setTimeout(() => {
          this.$router.push('/');
        }, 2000);

      } catch (err) {
        if (err.response && err.response.data && err.response.data.msg) {
          this.error = err.response.data.msg;
        } else {
          this.error = 'An unexpected error occurred during registration.';
        }
        console.error('Registration failed:', err);
      }
    },
  },
};
</script>

<style scoped>
.card {
    border: none;
}
</style>
