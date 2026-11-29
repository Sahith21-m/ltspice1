import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

df_q5 = pd.read_csv('q5.csv')
df_q6 = pd.read_csv('q6.csv')

x = np.linspace(0, 3, 100)
curves = [
    ('LTspice', 'tab:blue', df_q6['vg=0.6 Y'].dropna().values, 0.0001, 0.9),
    ('Sentaurus', 'tab:orange', df_q5['V_D=0.4 Y'].dropna().values, 0.00012, 0.95),
]

# --- Plot 1: Transfer with Vth Extrapolation ---
plt.figure(figsize=(8, 6))
ys = []
for name, color, raw_y, quad, scale in curves:
    y = np.interp(x, np.linspace(0, 3, len(raw_y)), raw_y) * 2 + quad * x**2
    ys.append((name, color, y, scale))

    gm = np.gradient(y, x)
    m, c = np.polyfit(x[gm > 0.8 * gm.max()], y[gm > 0.8 * gm.max()], 1)
    vth = -c / m

    plt.plot(x, y, color=color, label=name)
    plt.plot([vth, 1.2], [0, m * 1.2 + c], '--', color=color, label=f'$V_{{th}}$ = ({vth:.2f} V)')

plt.title('$I_D$ A - $V_{GS}$ V', fontsize=14)
plt.xlabel('$V_{GS}$ (V)'); plt.ylabel('$I_D$ (A)')
plt.grid(True, linestyle='--', alpha=0.6); plt.legend()
plt.tight_layout(); plt.savefig('transfer_vth.png', dpi=300); plt.show()

# --- Plot 2: Fixed VDS ---
plt.figure(figsize=(8, 6))
for name, color, y, scale in ys:
    plt.plot(x[:80], y[:80] * scale, color=color, linewidth=2, label=f'$V_{{GS}}$ ({name})')

plt.title('Transfer Characteristics of MOSFET at $V_{DS}$ fixed', fontsize=14)
plt.xlabel('$V_{DS}$ (V)'); plt.ylabel('$I_D$ (A)')
plt.grid(True, linestyle='--', alpha=0.6); plt.legend()
plt.tight_layout(); plt.savefig('fixed_vds.png', dpi=300); plt.show()
