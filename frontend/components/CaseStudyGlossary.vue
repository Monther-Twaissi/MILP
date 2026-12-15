<template>
  <details class="bg-white border border-gray-200 rounded-xl" :open="open">
    <summary class="px-6 py-4 cursor-pointer text-lg font-semibold text-gray-900 select-none">
      What the symbols mean
      <span class="ml-2 text-sm font-normal text-gray-500">(model variables and parameters from Chapter 3)</span>
    </summary>
    <div class="px-6 pb-6 overflow-x-auto">
      <table class="min-w-full text-sm">
        <thead class="text-gray-600 border-b">
          <tr>
            <th class="py-2 pr-4 text-left font-semibold">Symbol</th>
            <th class="py-2 pr-4 text-left font-semibold">Name</th>
            <th class="py-2 pr-4 text-left font-semibold">Meaning</th>
            <th class="py-2 text-left font-semibold">Comes from</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-gray-100">
          <tr v-for="g in glossary" :key="g.symbol" class="align-top">
            <td class="py-2 pr-4 font-mono text-indigo-700 whitespace-nowrap">{{ g.symbol }}</td>
            <td class="py-2 pr-4 font-medium text-gray-900 whitespace-nowrap">{{ g.name }}</td>
            <td class="py-2 pr-4 text-gray-700">{{ g.meaning }}</td>
            <td class="py-2 text-gray-500">{{ g.source }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </details>
</template>

<script setup>
defineProps({ open: { type: Boolean, default: false } })
</script>
