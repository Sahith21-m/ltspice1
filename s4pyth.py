import matplotlib.pyplot as plt
import pandas as pd

df = pd.read_csv('s4_1_1_IdVg.csv', sep='\t')
vg = df['vg1']

curves = [
    ('Id(M1)', 'Original S2 ($I_d-V_g$)', 'black', '-'),
    ('Id(M2)', '$U_A = U_B = 0$ (Enormal Off)', 'blue', '--'),
    ('Id(M3)', '$V_{SAT} \\times 100$ (HighFieldSat Off)', 'red', '-.'),
]

plt.figure(figsize=(8, 6))
for col, label, color, style in curves:
    plt.plot(vg, df[col], label=label, color=color, linestyle=style, linewidth=2)

plt.yscale('log')
plt.xlabel('Gate Voltage, $V_g$ (V)')
plt.ylabel('Drain Current, $I_d$ (A)')
plt.title('Overlay of $I_d-V_g$ Curves for Different TCAD Mobility Models ($V_d = 1.1$ V)')
plt.grid(True, which='both', linestyle='--', alpha=0.5)
plt.legend()
plt.tight_layout()
plt.savefig('S2_IdVg_Comparison.png', dpi=300)
plt.show()
