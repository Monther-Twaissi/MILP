<template>
  <div class="min-h-screen bg-gray-50">
    <nav class="bg-white shadow-sm border-b border-gray-200">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex justify-between h-16 items-center">
          <div class="flex items-center">
            <NuxtLink to="/" class="flex items-center space-x-3">
              <div class="w-10 h-10 bg-primary-600 rounded-lg flex items-center justify-center">
                <span class="text-white font-bold text-xl">SC</span>
              </div>
              <span class="text-xl font-bold text-gray-900">Supply Chain Optimizer</span>
            </NuxtLink>
          </div>
          <div class="text-sm text-gray-600">
            Sustainable Construction MILP
          </div>
        </div>
      </div>
    </nav>
    
    <main>
      <NuxtPage />
    </main>
    
    <footer class="bg-white border-t border-gray-200 mt-12">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <p class="text-center text-sm text-gray-500">
          Multi-Project, Multi-Resource, Multi-Supplier Supply Chain Optimization
        </p>
      </div>
    </footer>
  </div>
</template>

<script setup>
</script>
