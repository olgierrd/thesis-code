import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Define European NATO allies (as of post-Cold War expansion)
european_nato_allies = [
    'Albania', 'Belgium', 'Bulgaria', 'Croatia', 'Czech Republic',
    'Denmark', 'Estonia', 'Finland', 'France', 'Germany', 'Greece', 'Hungary',
    'Iceland', 'Italy', 'Latvia', 'Lithuania', 'Luxembourg', 'Montenegro',
    'Netherlands', 'North Macedonia', 'Norway', 'Poland', 'Portugal', 'Romania',
    'Slovakia', 'Slovenia', 'Spain', 'Sweden', 'Turkey', 'United Kingdom'
]

# Load the data
df = pd.read_csv('/Users/olgierrd/Library/CloudStorage/OneDrive-SGH/Master (Sem IV)/thesis/code/trade-register.csv')

# Rename columns for easier access
df = df.rename(columns={
    'Recipient': 'Recipient',
    'Supplier': 'Supplier',
    'Year of order': 'Year',
    'SIPRI TIV for total order': 'TIV_Total_Order'
})

# Convert 'TIV_Total_Order' to numeric, handling potential non-numeric values
df['TIV_Total_Order'] = pd.to_numeric(df['TIV_Total_Order'], errors='coerce')
df = df.dropna(subset=['TIV_Total_Order']) # Drop rows where TIV is not a number

# Filter for US exports to European NATO allies after the Cold War
us_nato_exports_post_cold_war = df[
    (df['Supplier'] == 'United States') &
    (df['Recipient'].isin(european_nato_allies)) &
    (df['Year'] >= 1991)
]

# Aggregate TIV by year and recipient
annual_exports_by_recipient = us_nato_exports_post_cold_war.groupby(['Year', 'Recipient'])['TIV_Total_Order'].sum().unstack(fill_value=0)

# Calculate total annual exports for the line graph
total_annual_exports = us_nato_exports_post_cold_war.groupby('Year')['TIV_Total_Order'].sum()

# Filter for European allies trading among themselves (excluding US as supplier)
european_intra_exports_post_cold_war = df[
    (df['Supplier'].isin(european_nato_allies)) &
    (df['Recipient'].isin(european_nato_allies)) &
    (df['Supplier'] != df['Recipient']) & # Exclude self-transfers
    (df['Year'] >= 1991)
]

# Aggregate TIV by year and supplier/recipient for intra-European transfers
total_european_intra_annual_exports = european_intra_exports_post_cold_war.groupby('Year')['TIV_Total_Order'].sum()

# --- Conflict Data ---
conflicts = [
    {"name": "Bosnia", "start": 1992, "end": 1995, "color": "gray"},
    {"name": "Kosovo", "start": 1998, "end": 1999, "color": "lightcoral"},
    {"name": "Afghanistan", "start": 2001, "end": 2021, "color": "khaki"},
    {"name": "Iraq", "start": 2003, "end": 2011, "color": "lightblue"},
    {"name": "Libya", "start": 2011, "end": 2011, "color": "plum"}
]

# --- Plotting in a grid ---
fig, axes = plt.subplots(2, 2, figsize=(20, 15))
fig.suptitle('Arms Transfers Involving European NATO Allies (1991-Present)', fontsize=16)

def add_conflict_indicators(ax):
    for conflict in conflicts:
        if conflict["start"] == conflict["end"]:
            ax.axvline(x=conflict["start"], color=conflict["color"], linestyle='--', alpha=0.7)
            # Position text slightly below the top of the axis
            y_pos = ax.get_ylim()[1] * 0.95
            ax.text(conflict["start"], y_pos, conflict["name"], rotation=90, 
                    verticalalignment='top', fontsize=10, fontweight='bold')
        else:
            ax.axvspan(conflict["start"], conflict["end"], color=conflict["color"], 
                       alpha=0.2, label=conflict["name"])

# Plot 1: Total US exports to European NATO allies over time (Line Graph)
sns.lineplot(x=total_annual_exports.index, y=total_annual_exports.values, marker='o', ax=axes[0, 0])
axes[0, 0].set_title('Total US Arms Exports to European NATO Allies')
axes[0, 0].set_xlabel('Year')
axes[0, 0].set_ylabel('SIPRI TIV for Total Order (Millions USD)')
axes[0, 0].grid(True)
add_conflict_indicators(axes[0, 0])

# Plot 2: Cumulative US exports to each European NATO ally (Bar Chart)
cumulative_exports_by_recipient = us_nato_exports_post_cold_war.groupby('Recipient')['TIV_Total_Order'].sum().sort_values(ascending=False)
sns.barplot(x=cumulative_exports_by_recipient.index, y=cumulative_exports_by_recipient.values, palette='viridis', ax=axes[0, 1])
axes[0, 1].set_title('Cumulative US Arms Exports to European NATO Allies')
axes[0, 1].set_xlabel('European NATO Ally')
axes[0, 1].set_ylabel('Cumulative SIPRI TIV for Total Order (Millions USD)')
axes[0, 1].tick_params(axis='x', rotation=90)
axes[0, 1].grid(axis='y')

# Plot 3: Stacked area chart showing annual exports by recipient
if not annual_exports_by_recipient.empty:
    annual_exports_by_recipient.plot(kind='area', stacked=True, colormap='tab20', ax=axes[1, 0])
    axes[1, 0].set_title('Annual US Arms Exports to European NATO Allies by Recipient')
    axes[1, 0].set_xlabel('Year')
    axes[1, 0].set_ylabel('SIPRI TIV for Total Order (Millions USD)')
    axes[1, 0].legend(title='Recipient', bbox_to_anchor=(1.05, 1), loc='upper left')
    axes[1, 0].grid(True)
    add_conflict_indicators(axes[1, 0])
else:
    axes[1, 0].set_title('No annual export data available')

# Plot 4: Total Intra-European NATO Arms Transfers (Line Graph)
if not total_european_intra_annual_exports.empty:
    sns.lineplot(x=total_european_intra_annual_exports.index, y=total_european_intra_annual_exports.values, 
                 marker='o', color='green', ax=axes[1, 1])
    axes[1, 1].set_title('Total Intra-European NATO Arms Transfers')
    axes[1, 1].set_xlabel('Year')
    axes[1, 1].set_ylabel('SIPRI TIV for Total Order (Millions USD)')
    axes[1, 1].grid(True)
    add_conflict_indicators(axes[1, 1])
else:
    axes[1, 1].set_title('No intra-European data available')

plt.tight_layout(rect=[0, 0.03, 1, 0.95])
plt.show()