<template>
  <div>
    <h3 class="text-lg font-semibold text-gray-900 mb-4">Constraints (Optional)</h3>
    <p class="text-sm text-gray-600 mb-4">
      Set optional constraints for the optimization model. Leave blank to omit.
    </p>
    
    <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
      <div>
        <label class="block text-sm font-medium text-gray-700 mb-2">
          Budget Cap
        </label>
        <input
          type="number"
          step="0.01"
          :value="budget"
          @input="$emit('update:budget', $event.target.value ? parseFloat($event.target.value) : null)"
          placeholder="No limit"
          class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
        />
      </div>
      
      <div>
        <label class="block text-sm font-medium text-gray-700 mb-2">
          Environmental Cap (E_max)
        </label>
        <input
          type="number"
          step="0.01"
          :value="eMax"
          @input="$emit('update:eMax', $event.target.value ? parseFloat($event.target.value) : null)"
          placeholder="No limit"
          class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
        />
      </div>
      
      <div>
        <label class="block text-sm font-medium text-gray-700 mb-2">
          Minimum Quality (Q_min)
        </label>
        <input
          type="number"
          step="0.01"
          :value="qMin"
          @input="$emit('update:qMin', $event.target.value ? parseFloat($event.target.value) : null)"
          placeholder="No minimum"
          class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
        />
      </div>
      
      <div>
        <label class="block text-sm font-medium text-gray-700 mb-2">
          Minimum Social (S_min)
        </label>
        <input
          type="number"
          step="0.01"
          :value="sMin"
          @input="$emit('update:sMin', $event.target.value ? parseFloat($event.target.value) : null)"
          placeholder="No minimum"
          class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
        />
      </div>
      
      <div>
        <label class="block text-sm font-medium text-gray-700 mb-2">
          Max Suppliers per Resource (K)
        </label>
        <input
          type="number"
          step="1"
          :value="kDefault"
          @input="$emit('update:kDefault', $event.target.value ? parseInt($event.target.value) : null)"
          placeholder="No limit"
          class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  budget: Number,
  eMax: Number,
  qMin: Number,
  sMin: Number,
  kDefault: Number
})

defineEmits(['update:budget', 'update:eMax', 'update:qMin', 'update:sMin', 'update:kDefault'])
</script>
