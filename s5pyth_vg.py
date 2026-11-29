
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

params = ['VTH0', 'TOXE', 'L(drawn)', 'XL', 'LINT', 'W(drawn)', 'WINT',
          'NDEP', 'NSD', 'XJ', 'NGATE', 'U0', 'VSAT', 'RDSW']
curves = [('Id(M1)', 'Low'), ('Id(M2)', 'Normal'), ('Id(M3)', 'High')]

for i, param in enumerate(params, start=1):
    df_vg = pd.read_csv(f's5_{i}_vg.csv', sep='\t').sort_values('vg1')
    df_vd = pd.read_csv(f's5_{i}_vd.csv', sep='\t').sort_values('vd1')
    fig, ax = plt.subplots(1, 3, figsize=(15, 5))

    print(f"\n===== {param} =====")
    for col, label in curves:
        x, y = df_vg['vg1'].values, df_vg[col].values

        # 1. Left Plot: Linear Scale + VTH Extraction
        line = ax[0].plot(x, y, label=label)[0]
        color = line.get_color()
        gm = np.gradient(y, x)
        steep = gm > 0.9 * gm.max()
        m, c = np.polyfit(x[steep], y[steep], 1)
        vth = -c / m
        ax[0].plot([vth, 1.2], [0, m * 1.2 + c], '--', color=color, label=f'{label} VTH = {vth:.2f} V')

        # 2. Middle Plot: Log Scale + Subthreshold Swing (SS)
        pos = y > 0
        xp, yp, ylog = x[pos], y[pos], np.log10(y[pos])
        ax[1].plot(xp, yp, color=color, label=label)
        gm_log = np.gradient(ylog, xp)
        steep_log = gm_log > 0.9 * gm_log.max()
        ml, cl = np.polyfit(xp[steep_log], ylog[steep_log], 1)
        ss = (1 / ml) * 1000
        ax[1].plot(xp[steep_log], 10**(ml * xp[steep_log] + cl), '--', color=color, label=f'{label} SS = {ss:.1f} mV/dec')

        # 3. Right Plot: Output Characteristics (ID - VDS)
        ax[2].plot(df_vd['vd1'], df_vd[col], color=color, label=label)
        print(f"{label:6s} -> VTH: {vth:.2f} V | SS: {ss:.2f} mV/dec")

    # Format & Save
    ax[0].set(ylim=(-0.0001, df_vg[['Id(M1)', 'Id(M2)', 'Id(M3)']].values.max() * 1.1),
              xlabel='$V_{GS}$ (V)', ylabel='$I_D$ (A)', title='$I_D - V_{GS}$ Linear')
    ax[1].set(yscale='log', xlabel='$V_{GS}$ (V)', ylabel='$I_D$ (A)', title='$I_D - V_{GS}$ Log Scale')
    ax[2].set(xlabel='$V_{DS}$ (V)', ylabel='$I_D$ (A)', title='$I_D - V_{DS}$ Output')

    for a in ax:
        a.grid(True, linestyle='--', alpha=0.6)
        a.legend()

    fig.suptitle(f'Parameter - {param}', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(f'{param}.png', dpi=600)
    plt.close()
