# Optimization Method Selection Guide

## Critical Decision: Which Method Should You Use?

This guide helps you choose between **Epsilon-Constraint** and **Weighted Objective** methods based on your specific requirements and constraints.

---

## Decision Tree

```
START: Do you have HARD REQUIREMENTS that MUST be satisfied?
│
├─ YES → Do you know the EXACT limits/minimums?
│   │
│   ├─ YES → Use EPSILON-CONSTRAINT
│   │         Examples:
│   │         - "Budget cannot exceed $50,000"
│   │         - "Environmental impact must be ≤ 2000"
│   │         - "Average quality must be ≥ 7.5"
│   │         - "Regulatory compliance required"
│   │
│   └─ NO → Use WEIGHTED OBJECTIVE
│             Examples:
│             - "We prefer lower environmental impact, but no hard limit"
│             - "Quality is important, but we're flexible"
│             - "Balance cost and sustainability"
│
└─ NO → Use WEIGHTED OBJECTIVE
          Examples:
          - "Explore different trade-offs"
          - "No strict requirements, just preferences"
          - "Want to see what's possible"
```

---

## Why Choose Epsilon-Constraint?

### ✅ Use Epsilon-Constraint When:

#### 1. **You Have Regulatory Requirements**
**Scenario:** Government contract requires environmental impact ≤ 2000 and quality ≥ 8.0

**Why Epsilon:**
- Guarantees compliance with regulations
- Clear pass/fail criteria
- Auditable and defensible
- No ambiguity in requirements

**Example:**
```json
{
  "objective_mode": "epsilon",
  "e_max": 2000,
  "q_min": 8.0
}
```

**Result:** Cheapest solution that meets regulations, or clear "infeasible" if impossible.

---

#### 2. **You Have Fixed Budget**
**Scenario:** Board approved exactly $50,000 for procurement

**Why Epsilon:**
- Hard budget constraint enforced
- Won't overspend
- Minimizes cost within budget
- Clear financial accountability

**Example:**
```json
{
  "objective_mode": "epsilon",
  "budget": 50000
}
```

**Result:** Optimal solution using ≤ $50,000, or infeasible if budget insufficient.

---

#### 3. **You Have Company Policies**
**Scenario:** Company policy: "All suppliers must have social score ≥ 7.0"

**Why Epsilon:**
- Enforces company standards
- No exceptions or compromises
- Policy compliance guaranteed
- Consistent with corporate values

**Example:**
```json
{
  "objective_mode": "epsilon",
  "s_min": 7.0
}
```

**Result:** Solution respects policy or tells you it's impossible.

---

#### 4. **You Need Clear Justification**
**Scenario:** Must present to stakeholders why specific suppliers were chosen

**Why Epsilon:**
- Easy to explain: "Cheapest solution meeting all requirements"
- No subjective weight choices to defend
- Clear, objective criteria
- Stakeholder-friendly

**Example:**
```json
{
  "objective_mode": "epsilon",
  "budget": 50000,
  "e_max": 2000,
  "q_min": 7.5,
  "s_min": 6.5
}
```

**Result:** "This is the minimum-cost solution that satisfies all our requirements."

---

#### 5. **You Want to Test Feasibility**
**Scenario:** "Can we achieve quality ≥ 8.0 with budget ≤ $40,000?"

**Why Epsilon:**
- Directly answers yes/no questions
- Identifies binding constraints
- Shows what's achievable
- Helps refine requirements

**Example:**
```json
{
  "objective_mode": "epsilon",
  "budget": 40000,
  "q_min": 8.0
}
```

**Result:** Either finds solution or tells you which constraint is too tight.

---

## Why Choose Weighted Objective?

### ✅ Use Weighted Objective When:

#### 1. **You Want to Explore Trade-offs**
**Scenario:** "How much does improving quality cost us?"

**Why Weighted:**
- Can run multiple scenarios with different weights
- See cost-quality-environment trade-offs
- No hard constraints to satisfy
- Flexible exploration

**Example:**
```json
// Scenario 1: Cost-focused
{"objective_mode": "weighted", "weights": {"wC": 1.0, "wE": 0.1, "wQ": 0.1, "wS": 0.1}}

// Scenario 2: Balanced
{"objective_mode": "weighted", "weights": {"wC": 1.0, "wE": 1.0, "wQ": 0.5, "wS": 0.5}}

// Scenario 3: Sustainability-focused
{"objective_mode": "weighted", "weights": {"wC": 0.5, "wE": 1.0, "wQ": 1.0, "wS": 1.0}}
```

**Result:** Three different solutions showing different trade-offs.

---

#### 2. **You Don't Know Exact Limits**
**Scenario:** "We want low environmental impact, but don't know what's achievable"

**Why Weighted:**
- No need to specify exact E_max
- Algorithm finds good balance
- Can adjust weights based on results
- Iterative refinement

**Example:**
```json
{
  "objective_mode": "weighted",
  "weights": {
    "wC": 1.0,
    "wE": 1.5,  // Higher weight = more important
    "wQ": 0.3,
    "wS": 0.3
  }
}
```

**Result:** Solution balancing cost and environment without hard limits.

---

#### 3. **You Have Competing Priorities**
**Scenario:** "We want low cost AND low environmental impact AND high quality"

**Why Weighted:**
- Explicitly balances multiple objectives
- Weights reflect relative importance
- Single optimal solution
- No need to prioritize one objective

**Example:**
```json
{
  "objective_mode": "weighted",
  "weights": {
    "wC": 1.0,   // Cost important
    "wE": 0.8,   // Environment almost as important
    "wQ": 0.5,   // Quality moderately important
    "wS": 0.3    // Social less important
  }
}
```

**Result:** Best compromise across all objectives.

---

#### 4. **You Want Flexibility**
**Scenario:** "Requirements might change, need adaptable solution"

**Why Weighted:**
- Easy to adjust weights
- No infeasibility issues
- Always finds a solution
- Quick to re-run with new priorities

**Example:**
```json
// Initial run
{"objective_mode": "weighted", "weights": {"wC": 1.0, "wE": 0.5, "wQ": 0.3, "wS": 0.2}}

// After feedback: "Make it more sustainable"
{"objective_mode": "weighted", "weights": {"wC": 0.8, "wE": 1.2, "wQ": 0.5, "wS": 0.5}}
```

**Result:** Quick iteration without constraint tuning.

---

#### 5. **You're in Early Planning**
**Scenario:** "Exploring options before finalizing requirements"

**Why Weighted:**
- See what's possible
- Understand trade-offs
- Inform constraint setting
- No commitment to specific limits

**Example:**
```json
{
  "objective_mode": "weighted",
  "weights": {"wC": 1.0, "wE": 1.0, "wQ": 1.0, "wS": 1.0}
}
```

**Result:** Balanced solution showing achievable levels for all metrics.

---

## Comparison Table

| Criterion | Epsilon-Constraint | Weighted Objective |
|-----------|-------------------|-------------------|
| **Have exact limits?** | ✅ Required | ❌ Not needed |
| **Regulatory compliance?** | ✅ Perfect | ⚠️ May not guarantee |
| **Fixed budget?** | ✅ Enforced | ⚠️ Soft preference |
| **Easy to explain?** | ✅ Very clear | ⚠️ Requires weight justification |
| **Explore trade-offs?** | ⚠️ Need multiple runs | ✅ Single run shows balance |
| **Risk of infeasibility?** | ⚠️ High if constraints tight | ✅ Almost always feasible |
| **Flexibility?** | ❌ Rigid constraints | ✅ Adjustable weights |
| **Stakeholder presentation?** | ✅ Objective criteria | ⚠️ Subjective weights |
| **Early planning?** | ⚠️ Need to know limits | ✅ Exploratory |
| **Multiple objectives?** | ⚠️ Only cost minimized | ✅ All balanced |

---

## Real-World Examples

### Example 1: Government Infrastructure Project

**Requirements:**
- Budget: $5 million (hard limit, approved by legislature)
- Environmental: Must comply with EPA standards (E ≤ 10,000)
- Quality: Minimum 8.0 (safety regulations)
- Social: Minimum 7.0 (local hiring requirements)

**Method:** **Epsilon-Constraint**

**Why:**
- All requirements are legally binding
- No flexibility on any constraint
- Must demonstrate compliance
- Auditable decision process

**Configuration:**
```json
{
  "objective_mode": "epsilon",
  "budget": 5000000,
  "e_max": 10000,
  "q_min": 8.0,
  "s_min": 7.0
}
```

---

### Example 2: Private Developer - Luxury Condos

**Requirements:**
- Want low cost, but quality is very important
- Prefer sustainable materials
- No hard budget limit
- Flexible on exact specifications

**Method:** **Weighted Objective**

**Why:**
- No regulatory constraints
- Priorities, not requirements
- Want to see best balance
- Can adjust based on results

**Configuration:**
```json
{
  "objective_mode": "weighted",
  "weights": {
    "wC": 0.7,   // Cost matters, but not primary
    "wE": 0.8,   // Sustainability important for marketing
    "wQ": 1.5,   // Quality is top priority
    "wS": 0.4    // Social responsibility moderate
  }
}
```

---

### Example 3: Non-Profit Affordable Housing

**Requirements:**
- Strict budget: $2 million (grant funding)
- Want sustainable materials (no hard limit)
- Quality must meet building codes (Q ≥ 6.0)
- Prefer local suppliers (no hard requirement)

**Method:** **Epsilon-Constraint** (with soft preferences handled via supplier pre-selection)

**Why:**
- Budget is absolute constraint (grant terms)
- Quality is regulatory requirement
- Environment and social are preferences, not requirements
- Clear accountability to donors

**Configuration:**
```json
{
  "objective_mode": "epsilon",
  "budget": 2000000,
  "q_min": 6.0
}
```

Then manually review results and consider environmental/social scores.

---

### Example 4: Corporate Campus Expansion

**Requirements:**
- "Sustainability is a core value"
- "Quality materials preferred"
- Budget around $10 million (flexible)
- Want to showcase environmental leadership

**Method:** **Weighted Objective**

**Why:**
- No hard constraints
- Multiple competing priorities
- Flexibility in budget
- Want optimal balance

**Configuration:**
```json
{
  "objective_mode": "weighted",
  "weights": {
    "wC": 1.0,   // Cost important
    "wE": 1.5,   // Environment very important (core value)
    "wQ": 1.0,   // Quality important
    "wS": 0.8    // Social responsibility important
  }
}
```

---

## Hybrid Approach

You can combine both methods:

### Step 1: Exploration (Weighted)
Run weighted objective to understand trade-offs:
```json
{"objective_mode": "weighted", "weights": {"wC": 1.0, "wE": 1.0, "wQ": 1.0, "wS": 1.0}}
```

**Result:** Cost = $45,000, Env = 1800, Quality = 8.2, Social = 7.5

### Step 2: Set Constraints (Epsilon)
Based on results, set realistic constraints:
```json
{
  "objective_mode": "epsilon",
  "budget": 50000,    // 10% buffer over weighted result
  "e_max": 2000,      // Slightly above weighted result
  "q_min": 8.0,       // Slightly below weighted result
  "s_min": 7.0        // Slightly below weighted result
}
```

**Result:** Minimum cost solution meeting all standards.

---

## Common Mistakes

### ❌ Mistake 1: Using Epsilon Without Knowing Limits
**Problem:** Setting E_max = 1000 when best possible is 1500
**Result:** Infeasible model
**Solution:** Use weighted first to understand achievable levels

### ❌ Mistake 2: Using Weighted for Regulatory Compliance
**Problem:** Weights don't guarantee constraint satisfaction
**Result:** May violate regulations
**Solution:** Use epsilon for hard requirements

### ❌ Mistake 3: Setting All Weights Equal
**Problem:** Doesn't reflect actual priorities
**Result:** Suboptimal solution
**Solution:** Differentiate weights based on importance

### ❌ Mistake 4: Too Many Tight Constraints
**Problem:** Budget = 30k, E_max = 1000, Q_min = 9.0, S_min = 8.0
**Result:** Infeasible
**Solution:** Relax one or more constraints

---

## Quick Reference

**Choose Epsilon-Constraint if you answer YES to:**
- [ ] Do you have a fixed budget that cannot be exceeded?
- [ ] Are there regulatory requirements you must meet?
- [ ] Do you have company policies with specific thresholds?
- [ ] Do you need to justify decisions to stakeholders objectively?
- [ ] Are you testing if specific requirements are achievable?

**Choose Weighted Objective if you answer YES to:**
- [ ] Do you want to explore different trade-offs?
- [ ] Are you unsure what limits are realistic?
- [ ] Do you have multiple competing priorities to balance?
- [ ] Do you need flexibility to adjust priorities?
- [ ] Are you in early planning without firm requirements?

---

## Summary

**Epsilon-Constraint = "Find the cheapest solution that meets ALL my requirements"**
- Best for: Compliance, fixed budgets, policies, stakeholder presentations
- Risk: May be infeasible if requirements too strict

**Weighted Objective = "Find the best balance across ALL my priorities"**
- Best for: Exploration, flexibility, multiple objectives, early planning
- Risk: May not satisfy implicit requirements

**When in doubt:** Start with Weighted to explore, then use Epsilon to enforce specific requirements.
