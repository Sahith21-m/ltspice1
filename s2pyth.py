import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

files = [
    ('s2_50mv_data.csv', 'VDS = 50 mV', 'blue', 'purple'),
    ('s2_1_1_data.csv', 'VDS = 1.1 V', 'red', 'darkorange'),
]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))

for file, label, color, t_color in files:
    df = pd.read_csv(file, sep='\t')
    vg = df['V1'].values
    id_val = df['Id(M1)'].values

    # 1. Extract IOFF, ION, and VTH (at peak gm)
    ioff = id_val[0]
    ion = id_val[np.argmin(np.abs(vg - 1.1))]

    gm = np.gradient(id_val, vg)
    pk = np.argmax(gm)
    vth = vg[pk] - (id_val[pk] / gm[pk])

    print(f"{label} -> IOFF: {ioff:.3e} A, ION: {ion:.3e} A, VTH: {vth:.4f} V")

    # 2. Left Plot (Linear + Peak Point + Exact Tangent Line)
    ax1.plot(vg, id_val, label=label, color=color, linewidth=2)
    ax1.scatter(vg[pk], id_val[pk], color=t_color, edgecolors='black', zorder=5)
    ax1.plot([vth, vg[pk] + 0.1], [0, id_val[pk] + gm[pk] * 0.1],
             '--', color=t_color, linewidth=1.8, label=f"$V_{{th}}$ ({label}) = {vth:.3f} V")

    # 3. Right Plot (Log Scale)
    ax2.plot(vg, id_val, label=label, color=color, linewidth=2)

# 4. Formatting & Saving
ax1.set(xlabel='Gate Voltage, $V_G$ (V)', ylabel='Drain Current, $I_D$ (A)',
        title='$I_D - V_G$ Transfer Characteristics (Linear Scale)')
ax1.grid(True, linestyle='--', alpha=0.5)
ax1.legend(loc='upper left')

ax2.set(yscale='log', xlabel='Gate Voltage, $V_G$ (V)', ylabel='Drain Current, $I_D$ (A) [Log Scale]',
        title='$I_D - V_G$ Transfer Characteristics (Logarithmic Scale)')
ax2.grid(True, which='both', linestyle='--', alpha=0.5)
ax2.legend(loc='lower right')

plt.tight_layout()
plt.savefig('s2.png', dpi=600)
plt.show()
