<template>
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
      <div class="container-fluid">
        <a class="navbar-brand" href="#">Parking App</a>
        <div class="d-flex align-items-center text-white">
          <span class="navbar-text me-3">
            Welcome, {{ username }}
          </span>
          <button @click="handleLogout" class="btn btn-outline-light">Logout</button>
        </div>
      </div>
    </nav>
  </template>
  
  <script>
  export default {
    name: 'AppHeader',
    computed: {
      username() {
        // Get username from the Vuex store
        const user = this.$store.state.user;
        return user ? user.username : 'Guest';
      }
    },
    methods: {
      handleLogout() {
        // Use the 'logout' action from the Vuex store
        this.$store.dispatch('logout');
        // Redirect to the login page
        this.$router.push('/');
      }
    }
  }
  </script>