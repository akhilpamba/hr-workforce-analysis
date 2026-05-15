# %%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# %%
df = pd.read_csv('hr_employee_data.csv')
df.shape

# %%
df.head()

# %%
df.dtypes

# %%
df.isnull().sum()

# %%
# a few nulls in compensation and performance_score - check patterns
df[df['compensation'].isnull()].head()

# %%
# these are all contractors - they have a different comp structure, flag them
df['is_contractor'] = df['employment_type'].str.lower().str.contains('contract').astype(int)

# for analysis, filter to FTE only
fte = df[df['is_contractor'] == 0].copy()
print(f"FTE employees: {len(fte)}")

# %%
# turnover rate overall
fte['voluntary_turnover'].value_counts(normalize=True)

# %%
# about 22% voluntary turnover rate

# %%
# turnover by department
dept_turnover = (
    fte.groupby('department')['voluntary_turnover']
    .agg(['mean', 'count'])
    .rename(columns={'mean': 'turnover_rate', 'count': 'headcount'})
    .sort_values('turnover_rate', ascending=False)
)
dept_turnover['turnover_rate'] = dept_turnover['turnover_rate'].round(3)
dept_turnover

# %%
plt.figure(figsize=(10, 5))
dept_turnover['turnover_rate'].plot(kind='bar', color='steelblue', edgecolor='white')
plt.title('Voluntary Turnover Rate by Department')
plt.ylabel('Turnover Rate')
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.savefig('plots/turnover_by_dept.png', dpi=150)
plt.show()

# %%
# tenure bands
fte['tenure_band'] = pd.cut(
    fte['tenure_months'],
    bins=[0, 6, 12, 24, 48, np.inf],
    labels=['<6mo', '6-12mo', '1-2yr', '2-4yr', '4yr+']
)

tenure_turnover = (
    fte.groupby('tenure_band')['voluntary_turnover']
    .agg(['mean', 'count'])
    .rename(columns={'mean': 'turnover_rate', 'count': 'headcount'})
)
tenure_turnover

# %%
# 1-2yr band has highest turnover - interesting, not the newest employees
plt.figure(figsize=(7, 4))
tenure_turnover['turnover_rate'].plot(kind='bar', color='coral', edgecolor='white')
plt.title('Voluntary Turnover Rate by Tenure Band')
plt.ylabel('Turnover Rate')
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig('plots/turnover_by_tenure.png', dpi=150)
plt.show()

# %%
# compensation quartiles
fte['comp_quartile'] = pd.qcut(fte['compensation'], q=4, labels=['Q1', 'Q2', 'Q3', 'Q4'])

comp_turnover = (
    fte.groupby('comp_quartile')['voluntary_turnover']
    .agg(['mean', 'count'])
    .rename(columns={'mean': 'turnover_rate', 'count': 'headcount'})
)
comp_turnover

# %%
# Q1 turnover is 3x Q4 - comp band is clearly a factor
plt.figure(figsize=(6, 4))
comp_turnover['turnover_rate'].plot(kind='bar', color='mediumpurple', edgecolor='white')
plt.title('Voluntary Turnover Rate by Compensation Quartile')
plt.ylabel('Turnover Rate')
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig('plots/turnover_by_comp.png', dpi=150)
plt.show()

# %%
# age distribution of churned vs retained
plt.figure(figsize=(8, 4))
sns.histplot(data=fte, x='age', hue='voluntary_turnover', bins=25, kde=True, alpha=0.6)
plt.title('Age Distribution: Churned vs Retained')
plt.tight_layout()
plt.show()

# %%
# save cleaned FTE data for hypothesis testing
fte.to_csv('data/fte_cleaned.csv', index=False)
