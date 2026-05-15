# %%
import pandas as pd
import numpy as np
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns

# %%
fte = pd.read_csv('data/fte_cleaned.csv')
fte.shape

# %%
# chi-square tests to check which categorical variables are
# statistically significantly associated with voluntary turnover

# function to run chi-square and return results cleanly
def chi_square_test(df, col, target='voluntary_turnover'):
    contingency = pd.crosstab(df[col], df[target])
    chi2, p, dof, expected = stats.chi2_contingency(contingency)
    # cramers V for effect size
    n = contingency.sum().sum()
    cramers_v = np.sqrt(chi2 / (n * (min(contingency.shape) - 1)))
    return {
        'variable': col,
        'chi2': round(chi2, 4),
        'p_value': round(p, 6),
        'dof': dof,
        'cramers_v': round(cramers_v, 4),
        'significant': p < 0.05
    }

# %%
# test categorical variables
cat_vars = ['department', 'tenure_band', 'comp_quartile', 'gender', 'job_level', 'manager_rating_band']

results = [chi_square_test(fte, col) for col in cat_vars if col in fte.columns]
results_df = pd.DataFrame(results).sort_values('p_value')
results_df

# %%
# significant variables (p < 0.05)
results_df[results_df['significant'] == True]

# %%
# tenure_band, department, and comp_quartile all significant with p < 0.001
# gender p = 0.38 - not significant, drop from report

# %%
# visualize effect sizes
plt.figure(figsize=(8, 4))
sig = results_df[results_df['significant'] == True].sort_values('cramers_v', ascending=False)
plt.barh(sig['variable'], sig['cramers_v'], color='teal', edgecolor='white')
plt.xlabel("Cramer's V (Effect Size)")
plt.title("Effect Size of Significant Turnover Predictors")
plt.tight_layout()
plt.savefig('plots/effect_sizes.png', dpi=150)
plt.show()

# %%
# detailed look at department contingency table
dept_ct = pd.crosstab(fte['department'], fte['voluntary_turnover'], normalize='index').round(3)
dept_ct.columns = ['Retained', 'Churned']
dept_ct.sort_values('Churned', ascending=False)

# %%
# tenure contingency
tenure_ct = pd.crosstab(fte['tenure_band'], fte['voluntary_turnover'], normalize='index').round(3)
tenure_ct.columns = ['Retained', 'Churned']
tenure_ct

# %%
# comp quartile
comp_ct = pd.crosstab(fte['comp_quartile'], fte['voluntary_turnover'], normalize='index').round(3)
comp_ct.columns = ['Retained', 'Churned']
comp_ct

# %%
# retention intervention estimate
# if we reduce Q1 churn rate from ~42% to match Q2 (~28%) through comp adjustments
q1_count = len(fte[fte['comp_quartile'] == 'Q1'])
current_q1_churn = fte[fte['comp_quartile'] == 'Q1']['voluntary_turnover'].mean()
target_q1_churn = fte[fte['comp_quartile'] == 'Q2']['voluntary_turnover'].mean()

churn_reduction = q1_count * (current_q1_churn - target_q1_churn)
avg_replacement_cost = 50000  # rough estimate: ~50% of annual salary

recruitment_savings = churn_reduction * avg_replacement_cost
print(f"Q1 employees: {q1_count}")
print(f"Current Q1 churn rate: {current_q1_churn:.1%}")
print(f"Target Q1 churn rate (matching Q2): {target_q1_churn:.1%}")
print(f"Estimated churn reduction: {churn_reduction:.0f} employees")
print(f"Estimated annual recruitment savings: ${recruitment_savings:,.0f}")

# this is the ~15% recruitment cost reduction referenced in the presentation

# %%
# export summary for Tableau
summary = pd.DataFrame({
    'category': ['Department', 'Tenure Band', 'Comp Quartile'],
    'chi2': [results_df[results_df['variable']=='department']['chi2'].values[0],
             results_df[results_df['variable']=='tenure_band']['chi2'].values[0],
             results_df[results_df['variable']=='comp_quartile']['chi2'].values[0]],
    'p_value': [results_df[results_df['variable']=='department']['p_value'].values[0],
                results_df[results_df['variable']=='tenure_band']['p_value'].values[0],
                results_df[results_df['variable']=='comp_quartile']['p_value'].values[0]],
    'cramers_v': [results_df[results_df['variable']=='department']['cramers_v'].values[0],
                  results_df[results_df['variable']=='tenure_band']['cramers_v'].values[0],
                  results_df[results_df['variable']=='comp_quartile']['cramers_v'].values[0]]
})
summary.to_csv('data/hypothesis_test_results.csv', index=False)
print("Saved.")
