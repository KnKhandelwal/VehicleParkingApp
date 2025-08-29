import { createStore } from 'vuex';
import axios from 'axios';

export default createStore({
  state: {
    token: localStorage.getItem('token') || null, // Get token from browser's local storage, if it exists
    user: JSON.parse(localStorage.getItem('user')) || null,
  },

  getters: {
    isAuthenticated: state => !!state.token,
    userRole: state => (state.user ? state.user.role : null),
  },

  mutations: {
    SET_TOKEN(state, token) {
      state.token = token;
      localStorage.setItem('token', token); // Save token to local storage
    },
    SET_USER(state, user) {
      state.user = user;
      localStorage.setItem('user', JSON.stringify(user)); // Save user details to local storage
    },
    LOGOUT(state) {
      state.token = null;
      state.user = null;
      localStorage.removeItem('token');
      localStorage.removeItem('user');
    },
  },

  actions: {
    async login({ commit }, credentials) {
      try {
        // Call the backend login API
        const response = await axios.post('/api/auth/login', credentials);
        const { access_token, user } = response.data;
        
        // Commit mutations to update the state
        commit('SET_TOKEN', access_token);
        commit('SET_USER', user);
        
        return user; // Return user data to the component
      } catch (error) {
        // If login fails, clear any old data
        commit('LOGOUT');
        throw error; 
      }
    },
    logout({ commit }) {
      commit('LOGOUT');
    },
  },
});