<template>
  <div class="landing-page-container">
    <div class="content-wrapper">
      <div class="welcome-section text-center">
        <h1 class="display-4 fw-bold">Vehicle Parking App</h1>
        <p class="lead">The easiest way to find and manage your parking.</p>
      </div>

      <div class="login-card">
        <div class="card shadow-lg">
          <div class="card-body p-4">
            <h3 class="card-title text-center mb-4">Login</h3>
            <form @submit.prevent="handleLogin">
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
              <div class="d-grid">
                <button type="submit" class="btn btn-primary">Login</button>
              </div>
            </form>
            <div class="text-center mt-3">
              <p>
                Don't have an account? 
                <router-link to="/register">Register here</router-link>
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'LoginView',
  data() {
    return {
      username: '',
      password: '',
      error: null,
    };
  },
  methods: {
    async handleLogin() {
      try {
        const user = await this.$store.dispatch('login', {
          username: this.username,
          password: this.password,
        });

        if (user.role === 'admin') {
          this.$router.push('/admin');
        } else {
          this.$router.push('/dashboard');
        }

      } catch (err) {
        if (err.response && err.response.data && err.response.data.msg) {
            this.error = err.response.data.msg;
        } else {
            this.error = 'An unexpected error occurred. Please try again.';
        }
        console.error('Login failed:', err);
      }
    },
  },
};
</script>

<style scoped>
.landing-page-container {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 100vh;
  padding: 2rem;
  background-color: #f8f9fa; 
}

.content-wrapper {
  max-width: 400px;
  width: 100%;
}

.welcome-section {
  color: #212529; 
  margin-bottom: 2rem;
}

.login-card .card {
  border: none;
  border-radius: 0.75rem;
}
</style>