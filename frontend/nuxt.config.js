export default defineNuxtConfig({
  modules: ['@nuxtjs/tailwindcss'],
  
  runtimeConfig: {
    public: {
      apiBase: process.env.API_BASE_URL ?? ''
    }
  },
  
  app: {
    head: {
      title: 'Supply Chain Optimizer',
      meta: [
        { charset: 'utf-8' },
        { name: 'viewport', content: 'width=device-width, initial-scale=1' },
        { name: 'description', content: 'Sustainable Construction Supply Chain Optimization using MILP' }
      ]
    }
  },
  
  routeRules: {
    '/api/**': { proxy: 'http://localhost:8000/api/**' }
  },

  devtools: { enabled: false }
})
