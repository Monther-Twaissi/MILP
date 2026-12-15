<template>
  <div class="bg-blue-50 border border-blue-200 rounded-lg p-6">
    <h3 class="text-lg font-semibold text-gray-900 mb-4">Objective Weights</h3>
    <p class="text-sm text-gray-600 mb-4">
      Configure weights for the weighted objective function. Higher weights increase importance.
    </p>
    
    <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
      <div>
        <label class="block text-sm font-medium text-gray-700 mb-2">
          Cost Weight (wC)
        </label>
        <input
          type="number"
          step="0.1"
          :value="modelValue.wC"
          @input="updateWeight('wC', $event.target.value)"
          class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
        />
      </div>
      
      <div>
        <label class="block text-sm font-medium text-gray-700 mb-2">
          Environmental Weight (wE)
        </label>
        <input
          type="number"
          step="0.1"
          :value="modelValue.wE"
          @input="updateWeight('wE', $event.target.value)"
          class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
        />
      </div>
      
      <div>
        <label class="block text-sm font-medium text-gray-700 mb-2">
          Quality Weight (wQ)
        </label>
        <input
          type="number"
          step="0.1"
          :value="modelValue.wQ"
          @input="updateWeight('wQ', $event.target.value)"
          class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
        />
      </div>
      
      <div>
        <label class="block text-sm font-medium text-gray-700 mb-2">
          Social Weight (wS)
        </label>
        <input
          type="number"
          step="0.1"
          :value="modelValue.wS"
          @input="updateWeight('wS', $event.target.value)"
          class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
const props = defineProps({
  modelValue: {
    type: Object,
    default: () => ({
      wC: 1.0,
      wE: 0.5,
      wQ: 0.3,
      wS: 0.2
    })
  }
})

const emit = defineEmits(['update:modelValue'])

const updateWeight = (key, value) => {
  emit('update:modelValue', {
    ...props.modelValue,
    [key]: parseFloat(value) || 0
  })
}
</script>
