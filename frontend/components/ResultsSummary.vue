<template>
  <div class="bg-gradient-to-r from-blue-50 to-indigo-50 rounded-lg shadow-lg p-8 mb-8 border-l-4 border-blue-500">
    <h2 class="text-2xl font-bold text-gray-900 mb-6">📊 Results Summary & Analysis</h2>
    
    <!-- Status Badge -->
    <div class="mb-6">
      <span v-if="results.status === 'optimal'" class="inline-flex items-center px-4 py-2 rounded-full text-sm font-semibold bg-green-100 text-green-800">
        ✓ Optimal Solution Found
      </span>
      <span v-else-if="results.status === 'infeasible'" class="inline-flex items-center px-4 py-2 rounded-full text-sm font-semibold bg-red-100 text-red-800">
        ✗ No Feasible Solution
      </span>
      <span v-else class="inline-flex items-center px-4 py-2 rounded-full text-sm font-semibold bg-yellow-100 text-yellow-800">
        ⚠ Error Occurred
      </span>
    </div>

    <!-- Optimal Solution Analysis -->
    <div v-if="results.status === 'optimal'" class="space-y-6">
      <!-- Method Explanation -->
      <div class="bg-white rounded-lg p-6 shadow-sm">
        <h3 class="text-lg font-bold text-gray-900 mb-3">🎯 Optimization Method</h3>
        <div v-if="results.objective_mode === 'epsilon'">
          <p class="text-gray-700 mb-2">
            <strong>Epsilon-Constraint Method:</strong> This solution minimizes total cost while satisfying all your specified constraints.
          </p>
          <p class="text-sm text-gray-600">
            ✓ This is the <strong>cheapest possible solution</strong> that meets all your requirements.
          </p>
        </div>
        <div v-else>
          <p class="text-gray-700 mb-2">
            <strong>Weighted Objective Method:</strong> This solution balances multiple objectives based on your specified weights.
          </p>
          <p class="text-sm text-gray-600">
            ✓ This is the <strong>best compromise</strong> across cost, environment, quality, and social objectives.
          </p>
        </div>
      </div>

      <!-- Key Findings -->
      <div class="bg-white rounded-lg p-6 shadow-sm">
        <h3 class="text-lg font-bold text-gray-900 mb-3">🔍 Key Findings</h3>
        <ul class="space-y-2 text-gray-700">
          <li class="flex items-start">
            <span class="text-blue-500 mr-2">•</span>
            <span><strong>Total Cost:</strong> {{ formatCurrency(results.kpis.total_cost) }} 
              <span v-if="constraintSummary?.budget_cap" class="text-sm text-gray-600">
                ({{ getPercentage(results.kpis.total_cost, constraintSummary.budget_cap) }}% of budget)
              </span>
            </span>
          </li>
          <li class="flex items-start">
            <span class="text-orange-500 mr-2">•</span>
            <span><strong>Environmental Impact:</strong> {{ formatNumber(results.kpis.total_env) }}
              <span v-if="constraintSummary?.env_cap" class="text-sm text-gray-600">
                ({{ getPercentage(results.kpis.total_env, constraintSummary.env_cap) }}% of limit)
              </span>
            </span>
          </li>
          <li class="flex items-start">
            <span class="text-green-500 mr-2">•</span>
            <span><strong>Average Quality:</strong> {{ formatNumber(results.kpis.avg_quality) }}/10
              <span v-if="constraintSummary?.q_min" class="text-sm text-gray-600">
                ({{ getPercentage(results.kpis.avg_quality, constraintSummary.q_min) }}% of minimum)
              </span>
            </span>
          </li>
          <li class="flex items-start">
            <span class="text-purple-500 mr-2">•</span>
            <span><strong>Average Social:</strong> {{ formatNumber(results.kpis.avg_social) }}/10
              <span v-if="constraintSummary?.s_min" class="text-sm text-gray-600">
                ({{ getPercentage(results.kpis.avg_social, constraintSummary.s_min) }}% of minimum)
              </span>
            </span>
          </li>
          <li class="flex items-start">
            <span class="text-indigo-500 mr-2">•</span>
            <span><strong>Suppliers Selected:</strong> {{ results.selected_suppliers?.length || 0 }} suppliers across {{ getResourceCount() }} resources</span>
          </li>
        </ul>
      </div>

      <!-- Constraint Analysis -->
      <div v-if="constraintSummary" class="bg-white rounded-lg p-6 shadow-sm">
        <h3 class="text-lg font-bold text-gray-900 mb-3">📋 Constraint Analysis</h3>
        <div class="space-y-3">
          <!-- Budget Analysis -->
          <div v-if="constraintSummary.budget_cap" class="flex items-center justify-between p-3 bg-gray-50 rounded">
            <div>
              <span class="font-semibold">Budget Constraint:</span>
              <span class="ml-2 text-sm text-gray-600">
                {{ formatCurrency(constraintSummary.budget_used) }} / {{ formatCurrency(constraintSummary.budget_cap) }}
              </span>
            </div>
            <div>
              <span v-if="isConstraintTight('budget')" class="px-3 py-1 bg-yellow-100 text-yellow-800 text-xs font-semibold rounded-full">
                Tight ({{ getUtilization('budget') }}%)
              </span>
              <span v-else class="px-3 py-1 bg-green-100 text-green-800 text-xs font-semibold rounded-full">
                Comfortable ({{ getUtilization('budget') }}%)
              </span>
            </div>
          </div>

          <!-- Environmental Analysis -->
          <div v-if="constraintSummary.env_cap" class="flex items-center justify-between p-3 bg-gray-50 rounded">
            <div>
              <span class="font-semibold">Environmental Cap:</span>
              <span class="ml-2 text-sm text-gray-600">
                {{ formatNumber(constraintSummary.env_used) }} / {{ formatNumber(constraintSummary.env_cap) }}
              </span>
            </div>
            <div>
              <span v-if="isConstraintTight('env')" class="px-3 py-1 bg-yellow-100 text-yellow-800 text-xs font-semibold rounded-full">
                Tight ({{ getUtilization('env') }}%)
              </span>
              <span v-else class="px-3 py-1 bg-green-100 text-green-800 text-xs font-semibold rounded-full">
                Comfortable ({{ getUtilization('env') }}%)
              </span>
            </div>
          </div>

          <!-- Quality Analysis -->
          <div v-if="constraintSummary.q_min" class="flex items-center justify-between p-3 bg-gray-50 rounded">
            <div>
              <span class="font-semibold">Quality Minimum:</span>
              <span class="ml-2 text-sm text-gray-600">
                {{ formatNumber(constraintSummary.avg_quality) }} / {{ formatNumber(constraintSummary.q_min) }}
              </span>
            </div>
            <div>
              <span v-if="isConstraintTight('quality')" class="px-3 py-1 bg-yellow-100 text-yellow-800 text-xs font-semibold rounded-full">
                Tight ({{ getCompliance('quality') }}%)
              </span>
              <span v-else class="px-3 py-1 bg-green-100 text-green-800 text-xs font-semibold rounded-full">
                Exceeded ({{ getCompliance('quality') }}%)
              </span>
            </div>
          </div>

          <!-- Social Analysis -->
          <div v-if="constraintSummary.s_min" class="flex items-center justify-between p-3 bg-gray-50 rounded">
            <div>
              <span class="font-semibold">Social Minimum:</span>
              <span class="ml-2 text-sm text-gray-600">
                {{ formatNumber(constraintSummary.avg_social) }} / {{ formatNumber(constraintSummary.s_min) }}
              </span>
            </div>
            <div>
              <span v-if="isConstraintTight('social')" class="px-3 py-1 bg-yellow-100 text-yellow-800 text-xs font-semibold rounded-full">
                Tight ({{ getCompliance('social') }}%)
              </span>
              <span v-else class="px-3 py-1 bg-green-100 text-green-800 text-xs font-semibold rounded-full">
                Exceeded ({{ getCompliance('social') }}%)
              </span>
            </div>
          </div>
        </div>
      </div>

      <!-- Recommendations -->
      <div class="bg-white rounded-lg p-6 shadow-sm">
        <h3 class="text-lg font-bold text-gray-900 mb-3">💡 Recommendations</h3>
        <div class="space-y-3">
          <div v-for="(recommendation, index) in getRecommendations()" :key="index" 
               class="flex items-start p-3 bg-blue-50 rounded-lg">
            <span class="text-blue-500 text-xl mr-3">{{ recommendation.icon }}</span>
            <div>
              <p class="font-semibold text-gray-900">{{ recommendation.title }}</p>
              <p class="text-sm text-gray-700 mt-1">{{ recommendation.description }}</p>
            </div>
          </div>
        </div>
      </div>

      <!-- What This Means -->
      <div class="bg-white rounded-lg p-6 shadow-sm border-l-4 border-green-500">
        <h3 class="text-lg font-bold text-gray-900 mb-3">✅ What This Means</h3>
        <div class="space-y-2 text-gray-700">
          <p v-if="results.objective_mode === 'epsilon'">
            <strong>Bottom Line:</strong> This is the most cost-effective solution that satisfies all your requirements. 
            You cannot reduce costs further without violating at least one constraint.
          </p>
          <p v-else>
            <strong>Bottom Line:</strong> This solution provides the best balance across all objectives based on your priorities. 
            Adjusting weights will shift the balance between cost, environment, quality, and social factors.
          </p>
          <p class="text-sm mt-3">
            <strong>Next Steps:</strong> Review the selected suppliers and material flows below. Download the Excel file for detailed analysis and procurement planning.
          </p>
        </div>
      </div>
    </div>

    <!-- Infeasible Analysis -->
    <div v-else-if="results.status === 'infeasible'" class="space-y-6">
      <div class="bg-white rounded-lg p-6 shadow-sm">
        <h3 class="text-lg font-bold text-red-600 mb-3">❌ Why Is This Infeasible?</h3>
        <p class="text-gray-700 mb-4">
          The optimization model could not find any solution that satisfies all your constraints. 
          This means your requirements are too strict or conflicting.
        </p>
        
        <div v-if="results.suggestions && results.suggestions.length > 0" class="mt-4">
          <h4 class="font-semibold text-gray-900 mb-2">Suggested Actions:</h4>
          <ul class="space-y-2">
            <li v-for="(suggestion, index) in results.suggestions" :key="index" 
                class="flex items-start p-3 bg-red-50 rounded">
              <span class="text-red-500 mr-2">→</span>
              <span class="text-gray-700">{{ suggestion }}</span>
            </li>
          </ul>
        </div>

        <div class="mt-6 p-4 bg-yellow-50 rounded-lg">
          <p class="font-semibold text-gray-900 mb-2">💡 How to Fix:</p>
          <ol class="list-decimal list-inside space-y-1 text-sm text-gray-700">
            <li>Review the suggestions above</li>
            <li>Relax one or more constraints (increase caps, decrease minimums)</li>
            <li>Add more suppliers or increase capacities in your Excel file</li>
            <li>Re-run the optimization</li>
          </ol>
        </div>
      </div>
    </div>

    <!-- Error Analysis -->
    <div v-else class="space-y-6">
      <div class="bg-white rounded-lg p-6 shadow-sm">
        <h3 class="text-lg font-bold text-yellow-600 mb-3">⚠️ Error Details</h3>
        <p class="text-gray-700 mb-4">{{ results.error_message }}</p>
        
        <div class="mt-4 p-4 bg-yellow-50 rounded-lg">
          <p class="font-semibold text-gray-900 mb-2">Common Solutions:</p>
          <ul class="list-disc list-inside space-y-1 text-sm text-gray-700">
            <li>If solver not found: Install CBC solver (see INSTALL_CBC_WINDOWS.md)</li>
            <li>If model error: Check your Excel file for data issues</li>
            <li>If timeout: Try reducing problem size or using Gurobi solver</li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
const props = defineProps({
  results: Object
})

const constraintSummary = computed(() => props.results?.constraint_summary)

const formatCurrency = (value) => {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(value)
}

const formatNumber = (value) => {
  return typeof value === 'number' ? value.toFixed(2) : value
}

const getPercentage = (value, total) => {
  return ((value / total) * 100).toFixed(1)
}

const getUtilization = (type) => {
  if (type === 'budget') {
    return getPercentage(constraintSummary.value.budget_used, constraintSummary.value.budget_cap)
  } else if (type === 'env') {
    return getPercentage(constraintSummary.value.env_used, constraintSummary.value.env_cap)
  }
  return 0
}

const getCompliance = (type) => {
  if (type === 'quality') {
    return getPercentage(constraintSummary.value.avg_quality, constraintSummary.value.q_min)
  } else if (type === 'social') {
    return getPercentage(constraintSummary.value.avg_social, constraintSummary.value.s_min)
  }
  return 0
}

const isConstraintTight = (type) => {
  const threshold = 90 // Consider tight if > 90% utilized
  if (type === 'budget') {
    return parseFloat(getUtilization('budget')) > threshold
  } else if (type === 'env') {
    return parseFloat(getUtilization('env')) > threshold
  } else if (type === 'quality') {
    return parseFloat(getCompliance('quality')) < 110 // Within 10% of minimum
  } else if (type === 'social') {
    return parseFloat(getCompliance('social')) < 110
  }
  return false
}

const getResourceCount = () => {
  if (!props.results?.selected_suppliers) return 0
  const resources = new Set(props.results.selected_suppliers.map(s => s.resource_id))
  return resources.size
}

const getRecommendations = () => {
  const recommendations = []
  
  // Budget recommendations
  if (constraintSummary.value?.budget_cap) {
    const budgetUtil = parseFloat(getUtilization('budget'))
    if (budgetUtil > 95) {
      recommendations.push({
        icon: '💰',
        title: 'Budget Almost Exhausted',
        description: `You're using ${budgetUtil.toFixed(1)}% of your budget. Consider increasing the budget cap if you need more flexibility.`
      })
    } else if (budgetUtil < 70) {
      recommendations.push({
        icon: '💡',
        title: 'Budget Underutilized',
        description: `Only ${budgetUtil.toFixed(1)}% of budget used. You could potentially improve quality or reduce environmental impact with remaining budget.`
      })
    }
  }
  
  // Environmental recommendations
  if (constraintSummary.value?.env_cap) {
    const envUtil = parseFloat(getUtilization('env'))
    if (envUtil > 95) {
      recommendations.push({
        icon: '🌱',
        title: 'Environmental Limit Nearly Reached',
        description: `Environmental impact at ${envUtil.toFixed(1)}% of cap. Consider selecting suppliers with lower environmental scores or increasing the cap.`
      })
    } else if (envUtil < 60) {
      recommendations.push({
        icon: '✨',
        title: 'Excellent Environmental Performance',
        description: `Only ${envUtil.toFixed(1)}% of environmental cap used. This solution is highly sustainable!`
      })
    }
  }
  
  // Quality recommendations
  if (constraintSummary.value?.q_min) {
    const qualityComp = parseFloat(getCompliance('quality'))
    if (qualityComp > 120) {
      recommendations.push({
        icon: '⭐',
        title: 'Quality Exceeds Requirements',
        description: `Average quality is ${qualityComp.toFixed(1)}% of minimum. Excellent material quality achieved!`
      })
    } else if (qualityComp < 105) {
      recommendations.push({
        icon: '⚠️',
        title: 'Quality Just Meets Minimum',
        description: `Quality is barely above minimum (${qualityComp.toFixed(1)}%). Consider if this is acceptable for your project.`
      })
    }
  }
  
  // Social recommendations
  if (constraintSummary.value?.s_min) {
    const socialComp = parseFloat(getCompliance('social'))
    if (socialComp > 120) {
      recommendations.push({
        icon: '🤝',
        title: 'Strong Social Responsibility',
        description: `Social score is ${socialComp.toFixed(1)}% of minimum. Great support for socially responsible suppliers!`
      })
    }
  }
  
  // Method-specific recommendations
  if (props.results.objective_mode === 'epsilon') {
    recommendations.push({
      icon: '🔄',
      title: 'Try Weighted Method',
      description: 'Want to explore trade-offs? Try the Weighted Objective method to see how different priorities affect the solution.'
    })
  } else {
    recommendations.push({
      icon: '🎯',
      title: 'Enforce Hard Constraints',
      description: 'Need to guarantee specific limits? Switch to Epsilon-Constraint method to enforce hard requirements.'
    })
  }
  
  return recommendations
}
</script>
