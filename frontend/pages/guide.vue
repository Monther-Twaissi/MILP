<template>
  <div class="min-h-screen bg-gray-50">
    <div class="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <!-- Header -->
      <div class="mb-8">
        <NuxtLink to="/" class="text-primary-600 hover:text-primary-700 font-medium mb-4 inline-block">
          ← Back to Home
        </NuxtLink>
        <h1 class="text-4xl font-bold text-gray-900 mb-4">User Guide</h1>
        <p class="text-xl text-gray-600">Complete guide to using the Supply Chain Optimizer</p>
      </div>

      <!-- Quick Navigation -->
      <div class="bg-white rounded-lg shadow-md p-6 mb-8">
        <h2 class="text-xl font-bold text-gray-900 mb-4">Quick Navigation</h2>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
          <a href="#getting-started" class="text-blue-600 hover:text-blue-700 hover:underline">→ Getting Started</a>
          <a href="#excel-preparation" class="text-blue-600 hover:text-blue-700 hover:underline">→ Excel File Preparation</a>
          <a href="#using-app" class="text-blue-600 hover:text-blue-700 hover:underline">→ Using the Application</a>
          <a href="#optimization-methods" class="text-blue-600 hover:text-blue-700 hover:underline">→ Optimization Methods</a>
          <a href="#understanding-results" class="text-blue-600 hover:text-blue-700 hover:underline">→ Understanding Results</a>
          <a href="#best-practices" class="text-blue-600 hover:text-blue-700 hover:underline">→ Best Practices</a>
        </div>
      </div>

      <!-- Content Sections -->
      <div class="space-y-8">
        
        <!-- Getting Started -->
        <section id="getting-started" class="bg-white rounded-lg shadow-md p-8">
          <h2 class="text-2xl font-bold text-gray-900 mb-4">🚀 Getting Started</h2>
          <div class="prose max-w-none">
            <p class="text-gray-700 mb-4">
              The Supply Chain Optimizer helps you find the best combination of suppliers for your construction projects
              while considering cost, environmental impact, quality, and social responsibility.
            </p>
            
            <h3 class="text-xl font-semibold text-gray-900 mt-6 mb-3">What You Need</h3>
            <ul class="list-disc list-inside space-y-2 text-gray-700">
              <li>An Excel file with your project data (7 required sheets)</li>
              <li>Clear understanding of your constraints (budget, quality minimums, etc.)</li>
              <li>Decision on optimization method (Epsilon or Weighted)</li>
            </ul>

            <h3 class="text-xl font-semibold text-gray-900 mt-6 mb-3">Basic Workflow</h3>
            <ol class="list-decimal list-inside space-y-2 text-gray-700">
              <li><strong>Prepare Excel file</strong> with projects, resources, suppliers, and demand data</li>
              <li><strong>Upload file</strong> to the application</li>
              <li><strong>Choose optimization method</strong> (Epsilon-Constraint or Weighted Objective)</li>
              <li><strong>Set constraints/weights</strong> based on your requirements</li>
              <li><strong>Run optimization</strong> and review results</li>
              <li><strong>Download Excel report</strong> for detailed analysis</li>
            </ol>
          </div>
        </section>

        <!-- Excel Preparation -->
        <section id="excel-preparation" class="bg-white rounded-lg shadow-md p-8">
          <h2 class="text-2xl font-bold text-gray-900 mb-4">📊 Excel File Preparation</h2>
          <div class="prose max-w-none">
            <p class="text-gray-700 mb-4">
              Your Excel file must contain exactly 7 sheets with specific column names. All sheet and column names are case-sensitive.
            </p>

            <div class="space-y-6">
              <!-- Projects Sheet -->
              <div class="border-l-4 border-blue-500 pl-4">
                <h3 class="text-lg font-semibold text-gray-900 mb-2">1. Projects Sheet</h3>
                <p class="text-sm text-gray-600 mb-2">Defines all construction projects</p>
                <div class="bg-gray-50 rounded p-3">
                  <p class="font-mono text-sm"><strong>Columns:</strong> project_id, project_name, region</p>
                  <p class="text-sm text-gray-600 mt-1"><strong>Example:</strong> P1, Building A, North</p>
                </div>
              </div>

              <!-- Resources Sheet -->
              <div class="border-l-4 border-green-500 pl-4">
                <h3 class="text-lg font-semibold text-gray-900 mb-2">2. Resources Sheet</h3>
                <p class="text-sm text-gray-600 mb-2">Defines materials/resources needed</p>
                <div class="bg-gray-50 rounded p-3">
                  <p class="font-mono text-sm"><strong>Columns:</strong> resource_id, resource_name, unit</p>
                  <p class="text-sm text-gray-600 mt-1"><strong>Example:</strong> R1, Concrete, m3</p>
                </div>
              </div>

              <!-- Suppliers Sheet -->
              <div class="border-l-4 border-purple-500 pl-4">
                <h3 class="text-lg font-semibold text-gray-900 mb-2">3. Suppliers Sheet</h3>
                <p class="text-sm text-gray-600 mb-2">Defines available suppliers</p>
                <div class="bg-gray-50 rounded p-3">
                  <p class="font-mono text-sm"><strong>Columns:</strong> supplier_id, supplier_name, location</p>
                  <p class="text-sm text-gray-600 mt-1"><strong>Example:</strong> S1, ABC Materials, City A</p>
                </div>
              </div>

              <!-- Periods Sheet -->
              <div class="border-l-4 border-yellow-500 pl-4">
                <h3 class="text-lg font-semibold text-gray-900 mb-2">4. Periods Sheet</h3>
                <p class="text-sm text-gray-600 mb-2">Defines time periods for planning</p>
                <div class="bg-gray-50 rounded p-3">
                  <p class="font-mono text-sm"><strong>Columns:</strong> period_id, period_name, mode</p>
                  <p class="text-sm text-gray-600 mt-1"><strong>Example:</strong> T1, Week 1, weekly</p>
                </div>
              </div>

              <!-- Demand Sheet -->
              <div class="border-l-4 border-red-500 pl-4">
                <h3 class="text-lg font-semibold text-gray-900 mb-2">5. Demand Sheet</h3>
                <p class="text-sm text-gray-600 mb-2">Specifies material requirements</p>
                <div class="bg-gray-50 rounded p-3">
                  <p class="font-mono text-sm"><strong>Columns:</strong> project_id, resource_id, period_id, demand_qty</p>
                  <p class="text-sm text-gray-600 mt-1"><strong>Example:</strong> P1, R1, T1, 100</p>
                </div>
              </div>

              <!-- Supply Sheet -->
              <div class="border-l-4 border-orange-500 pl-4">
                <h3 class="text-lg font-semibold text-gray-900 mb-2">6. Supply Sheet</h3>
                <p class="text-sm text-gray-600 mb-2">Defines supplier capacities and metrics</p>
                <div class="bg-gray-50 rounded p-3">
                  <p class="font-mono text-sm"><strong>Columns:</strong> supplier_id, resource_id, period_id, capacity_qty, unit_cost, quality_q, env_e, social_s</p>
                  <p class="text-sm text-gray-600 mt-1"><strong>Metrics:</strong></p>
                  <ul class="text-sm text-gray-600 mt-1 ml-4 space-y-1">
                    <li>• <strong>quality_q:</strong> 0-10 (higher is better)</li>
                    <li>• <strong>env_e:</strong> Environmental impact (lower is better)</li>
                    <li>• <strong>social_s:</strong> 0-10 (higher is better)</li>
                  </ul>
                </div>
              </div>

              <!-- Model Sheet -->
              <div class="border-l-4 border-gray-500 pl-4">
                <h3 class="text-lg font-semibold text-gray-900 mb-2">7. Model Sheet (Optional)</h3>
                <p class="text-sm text-gray-600 mb-2">Default configuration parameters</p>
                <div class="bg-gray-50 rounded p-3">
                  <p class="text-sm text-gray-600">Parameters can be overridden in the web interface</p>
                </div>
              </div>
            </div>

            <div class="bg-blue-50 border border-blue-200 rounded-lg p-4 mt-6">
              <p class="text-sm font-semibold text-blue-900 mb-2">💡 Tip: Generate a Template</p>
              <p class="text-sm text-blue-800">Run <code class="bg-blue-100 px-2 py-1 rounded">python scripts/generate_template.py</code> to create a sample Excel file with realistic data.</p>
            </div>
          </div>
        </section>

        <!-- Using the Application -->
        <section id="using-app" class="bg-white rounded-lg shadow-md p-8">
          <h2 class="text-2xl font-bold text-gray-900 mb-4">💻 Using the Application</h2>
          <div class="prose max-w-none">
            
            <h3 class="text-xl font-semibold text-gray-900 mb-3">Step 1: Upload Excel File</h3>
            <ul class="list-disc list-inside space-y-2 text-gray-700 mb-6">
              <li>Drag and drop your Excel file or click to browse</li>
              <li>Wait for validation (2-5 seconds)</li>
              <li>Review the summary showing counts of projects, resources, suppliers, etc.</li>
              <li>If validation fails, check error messages for specific issues</li>
            </ul>

            <h3 class="text-xl font-semibold text-gray-900 mb-3">Step 2: Choose Optimization Method</h3>
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
              <div class="border border-blue-200 rounded-lg p-4 bg-blue-50">
                <h4 class="font-semibold text-blue-900 mb-2">Epsilon-Constraint</h4>
                <p class="text-sm text-blue-800 mb-2">Minimizes cost while satisfying all constraints</p>
                <p class="text-xs text-blue-700"><strong>Use when:</strong> You have fixed budgets, regulatory requirements, or company policies</p>
              </div>
              <div class="border border-green-200 rounded-lg p-4 bg-green-50">
                <h4 class="font-semibold text-green-900 mb-2">Weighted Objective</h4>
                <p class="text-sm text-green-800 mb-2">Balances multiple objectives using weights</p>
                <p class="text-xs text-green-700"><strong>Use when:</strong> You want to explore trade-offs or have competing priorities</p>
              </div>
            </div>

            <h3 class="text-xl font-semibold text-gray-900 mb-3">Step 3: Configure Parameters</h3>
            <p class="text-gray-700 mb-2"><strong>For Epsilon-Constraint:</strong></p>
            <ul class="list-disc list-inside space-y-1 text-gray-700 mb-4 ml-4">
              <li><strong>Budget:</strong> Maximum total cost allowed</li>
              <li><strong>E_max:</strong> Maximum environmental impact</li>
              <li><strong>Q_min:</strong> Minimum average quality score</li>
              <li><strong>S_min:</strong> Minimum average social score</li>
              <li><strong>K:</strong> Maximum suppliers per resource</li>
            </ul>

            <p class="text-gray-700 mb-2"><strong>For Weighted Objective:</strong></p>
            <ul class="list-disc list-inside space-y-1 text-gray-700 mb-4 ml-4">
              <li><strong>wC:</strong> Cost weight (higher = more important)</li>
              <li><strong>wE:</strong> Environmental weight</li>
              <li><strong>wQ:</strong> Quality weight</li>
              <li><strong>wS:</strong> Social weight</li>
            </ul>

            <h3 class="text-xl font-semibold text-gray-900 mb-3">Step 4: Run Optimization</h3>
            <ul class="list-disc list-inside space-y-2 text-gray-700">
              <li>Click "Run Optimization" button</li>
              <li>Wait for solver (typically 1-30 seconds)</li>
              <li>Automatically redirected to results page</li>
            </ul>
          </div>
        </section>

        <!-- Optimization Methods -->
        <section id="optimization-methods" class="bg-white rounded-lg shadow-md p-8">
          <h2 class="text-2xl font-bold text-gray-900 mb-4">🎯 Optimization Methods Explained</h2>
          <div class="prose max-w-none">
            
            <div class="bg-gradient-to-r from-blue-50 to-blue-100 rounded-lg p-6 mb-6">
              <h3 class="text-xl font-semibold text-blue-900 mb-3">Epsilon-Constraint Method</h3>
              <p class="text-blue-800 mb-3">
                <strong>Goal:</strong> Find the cheapest solution that satisfies ALL your requirements
              </p>
              <p class="text-sm text-blue-700 mb-2"><strong>How it works:</strong></p>
              <ul class="list-disc list-inside space-y-1 text-sm text-blue-700 ml-4">
                <li>Minimizes total cost</li>
                <li>Enforces hard limits on budget, environment, quality, social</li>
                <li>Guarantees constraint satisfaction</li>
              </ul>
              <p class="text-sm text-blue-700 mt-3">
                <strong>Best for:</strong> Regulatory compliance, fixed budgets, company policies, stakeholder presentations
              </p>
            </div>

            <div class="bg-gradient-to-r from-green-50 to-green-100 rounded-lg p-6">
              <h3 class="text-xl font-semibold text-green-900 mb-3">Weighted Objective Method</h3>
              <p class="text-green-800 mb-3">
                <strong>Goal:</strong> Find the best balance across ALL your priorities
              </p>
              <p class="text-sm text-green-700 mb-2"><strong>How it works:</strong></p>
              <ul class="list-disc list-inside space-y-1 text-sm text-green-700 ml-4">
                <li>Combines cost, environment, quality, social into single objective</li>
                <li>Uses weights to reflect relative importance</li>
                <li>Finds optimal compromise</li>
              </ul>
              <p class="text-sm text-green-700 mt-3">
                <strong>Best for:</strong> Exploring trade-offs, flexible requirements, multiple competing priorities
              </p>
            </div>

            <div class="bg-yellow-50 border border-yellow-200 rounded-lg p-4 mt-6">
              <p class="text-sm font-semibold text-yellow-900 mb-2">📖 Detailed Comparison</p>
              <p class="text-sm text-yellow-800">
                For a comprehensive guide on choosing between methods, see the 
                <NuxtLink to="/" class="text-yellow-900 underline font-semibold">METHOD_SELECTION_GUIDE.md</NuxtLink> 
                in your project folder.
              </p>
            </div>
          </div>
        </section>

        <!-- Understanding Results -->
        <section id="understanding-results" class="bg-white rounded-lg shadow-md p-8">
          <h2 class="text-2xl font-bold text-gray-900 mb-4">📈 Understanding Results</h2>
          <div class="prose max-w-none">
            
            <h3 class="text-xl font-semibold text-gray-900 mb-3">Result Status</h3>
            <div class="space-y-3 mb-6">
              <div class="flex items-start">
                <span class="inline-flex items-center px-3 py-1 rounded-full text-sm font-semibold bg-green-100 text-green-800 mr-3">OPTIMAL</span>
                <p class="text-gray-700">Solution found! This is the best possible solution.</p>
              </div>
              <div class="flex items-start">
                <span class="inline-flex items-center px-3 py-1 rounded-full text-sm font-semibold bg-red-100 text-red-800 mr-3">INFEASIBLE</span>
                <p class="text-gray-700">No solution exists that satisfies all constraints. Relax one or more constraints.</p>
              </div>
              <div class="flex items-start">
                <span class="inline-flex items-center px-3 py-1 rounded-full text-sm font-semibold bg-yellow-100 text-yellow-800 mr-3">ERROR</span>
                <p class="text-gray-700">Solver or configuration problem. Check error message.</p>
              </div>
            </div>

            <h3 class="text-xl font-semibold text-gray-900 mb-3">Key Performance Indicators (KPIs)</h3>
            <ul class="space-y-2 text-gray-700 mb-6">
              <li><strong>Total Cost:</strong> Sum of all procurement costs (lower is better)</li>
              <li><strong>Total Environmental Impact:</strong> Sum of environmental scores × quantities (lower is better)</li>
              <li><strong>Average Quality:</strong> Weighted average quality across all shipments (0-10, higher is better)</li>
              <li><strong>Average Social:</strong> Weighted average social score (0-10, higher is better)</li>
            </ul>

            <h3 class="text-xl font-semibold text-gray-900 mb-3">Visual Charts</h3>
            <p class="text-gray-700 mb-3">The results page includes interactive charts:</p>
            <ul class="list-disc list-inside space-y-1 text-gray-700 ml-4 mb-6">
              <li>Cost & Environmental Impact comparison</li>
              <li>Quality & Social scores distribution</li>
              <li>Supply by Supplier breakdown</li>
              <li>Demand by Project visualization</li>
              <li>Constraint compliance analysis</li>
            </ul>

            <h3 class="text-xl font-semibold text-gray-900 mb-3">Downloading Results</h3>
            <p class="text-gray-700 mb-2">
              Click "Download Excel Results" to get a comprehensive report with:
            </p>
            <ul class="list-disc list-inside space-y-1 text-gray-700 ml-4">
              <li>Summary sheet (KPIs, settings, constraints)</li>
              <li>Selected Suppliers list</li>
              <li>Material Flows (detailed shipment plan)</li>
              <li>Aggregations by Project and Supplier</li>
            </ul>
          </div>
        </section>

        <!-- Best Practices -->
        <section id="best-practices" class="bg-white rounded-lg shadow-md p-8">
          <h2 class="text-2xl font-bold text-gray-900 mb-4">✨ Best Practices</h2>
          <div class="prose max-w-none">
            
            <h3 class="text-xl font-semibold text-gray-900 mb-3">Data Preparation</h3>
            <ul class="list-disc list-inside space-y-2 text-gray-700 mb-6">
              <li><strong>Start Small:</strong> Test with 2-3 projects first, then scale up</li>
              <li><strong>Validate Data:</strong> Ensure total capacity ≥ total demand</li>
              <li><strong>Use Consistent Units:</strong> Same currency, same measurement units</li>
              <li><strong>Quality Metrics:</strong> Use 0-10 scale consistently, document what scores mean</li>
            </ul>

            <h3 class="text-xl font-semibold text-gray-900 mb-3">Constraint Setting</h3>
            <ul class="list-disc list-inside space-y-2 text-gray-700 mb-6">
              <li><strong>Start Loose:</strong> Begin with no constraints, see unconstrained solution</li>
              <li><strong>Realistic Limits:</strong> Don't set E_max lower than best possible case</li>
              <li><strong>Budget Planning:</strong> Calculate minimum cost first, add 10-20% buffer</li>
            </ul>

            <h3 class="text-xl font-semibold text-gray-900 mb-3">Running Optimizations</h3>
            <ul class="list-disc list-inside space-y-2 text-gray-700 mb-6">
              <li><strong>Iterative Approach:</strong> Run with defaults → analyze → adjust → re-run</li>
              <li><strong>Scenario Analysis:</strong> Save multiple Excel files with different parameters</li>
              <li><strong>Sensitivity Analysis:</strong> Try different constraint values to see impact</li>
            </ul>

            <h3 class="text-xl font-semibold text-gray-900 mb-3">Common Pitfalls to Avoid</h3>
            <div class="space-y-3">
              <div class="bg-red-50 border-l-4 border-red-500 p-4">
                <p class="text-sm font-semibold text-red-900">❌ Setting impossible constraints</p>
                <p class="text-sm text-red-800">Solution: Relax constraints gradually until feasible</p>
              </div>
              <div class="bg-red-50 border-l-4 border-red-500 p-4">
                <p class="text-sm font-semibold text-red-900">❌ Ignoring capacity limits</p>
                <p class="text-sm text-red-800">Solution: Ensure Σ capacity ≥ Σ demand for each resource-period</p>
              </div>
              <div class="bg-red-50 border-l-4 border-red-500 p-4">
                <p class="text-sm font-semibold text-red-900">❌ Unrealistic quality scores</p>
                <p class="text-sm text-red-800">Solution: Use actual supplier data or industry benchmarks</p>
              </div>
            </div>
          </div>
        </section>

        <!-- Additional Resources -->
        <section class="bg-gradient-to-r from-indigo-50 to-purple-50 rounded-lg shadow-md p-8">
          <h2 class="text-2xl font-bold text-gray-900 mb-4">📚 Additional Resources</h2>
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div class="bg-white rounded-lg p-4 shadow-sm">
              <h3 class="font-semibold text-gray-900 mb-2">📖 Documentation Files</h3>
              <ul class="space-y-1 text-sm text-gray-700">
                <li>• METHOD_SELECTION_GUIDE.md</li>
                <li>• TECHNICAL_DOCUMENTATION.md</li>
                <li>• API_DOCUMENTATION.md</li>
                <li>• TROUBLESHOOTING.md</li>
              </ul>
            </div>
            <div class="bg-white rounded-lg p-4 shadow-sm">
              <h3 class="font-semibold text-gray-900 mb-2">🔧 Helpful Commands</h3>
              <ul class="space-y-1 text-sm text-gray-700">
                <li>• Generate template: <code class="bg-gray-100 px-1 rounded">python scripts/generate_template.py</code></li>
                <li>• Start app: Double-click <code class="bg-gray-100 px-1 rounded">START_APP.bat</code></li>
                <li>• Stop app: Double-click <code class="bg-gray-100 px-1 rounded">STOP_APP.bat</code></li>
              </ul>
            </div>
          </div>
        </section>

      </div>

      <!-- Back to Top -->
      <div class="mt-12 text-center">
        <NuxtLink to="/" class="inline-block bg-primary-600 text-white px-8 py-3 rounded-lg font-semibold hover:bg-primary-700 transition-colors">
          Back to Home
        </NuxtLink>
      </div>
    </div>
  </div>
</template>

<script setup>
// Page metadata
useHead({
  title: 'User Guide - Supply Chain Optimizer',
  meta: [
    { name: 'description', content: 'Complete guide to using the Sustainable Construction Supply Chain Optimizer' }
  ]
})
</script>
