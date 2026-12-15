<template>
  <div>
    <label class="block text-sm font-medium text-gray-700 mb-3">
      Optimization Method
    </label>
    <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
      <div
        @click="selectMode('epsilon')"
        :class="[
          'border-2 rounded-lg p-4 cursor-pointer transition-all',
          modelValue === 'epsilon' 
            ? 'border-primary-500 bg-primary-50' 
            : 'border-gray-300 hover:border-gray-400'
        ]"
      >
        <div class="flex items-start">
          <div class="flex-shrink-0">
            <div :class="[
              'w-5 h-5 rounded-full border-2 flex items-center justify-center',
              modelValue === 'epsilon' ? 'border-primary-500' : 'border-gray-300'
            ]">
              <div v-if="modelValue === 'epsilon'" class="w-3 h-3 rounded-full bg-primary-500"></div>
            </div>
          </div>
          <div class="ml-3">
            <h3 class="text-lg font-semibold text-gray-900">Epsilon-Constraint</h3>
            <p class="text-sm text-gray-600 mt-1">
              Minimize cost while satisfying environmental, quality, and social constraints (default)
            </p>
          </div>
        </div>
      </div>
      
      <div
        @click="selectMode('weighted')"
        :class="[
          'border-2 rounded-lg p-4 cursor-pointer transition-all',
          modelValue === 'weighted' 
            ? 'border-primary-500 bg-primary-50' 
            : 'border-gray-300 hover:border-gray-400'
        ]"
      >
        <div class="flex items-start">
          <div class="flex-shrink-0">
            <div :class="[
              'w-5 h-5 rounded-full border-2 flex items-center justify-center',
              modelValue === 'weighted' ? 'border-primary-500' : 'border-gray-300'
            ]">
              <div v-if="modelValue === 'weighted'" class="w-3 h-3 rounded-full bg-primary-500"></div>
            </div>
          </div>
          <div class="ml-3">
            <h3 class="text-lg font-semibold text-gray-900">Weighted Single Objective</h3>
            <p class="text-sm text-gray-600 mt-1">
              Combine all objectives using custom weights
            </p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
const props = defineProps({
  modelValue: {
    type: String,
    default: 'epsilon'
  }
})

const emit = defineEmits(['update:modelValue'])

const selectMode = (mode) => {
  emit('update:modelValue', mode)
}
</script>
