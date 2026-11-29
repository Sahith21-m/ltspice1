import numpy as np
import matplotlib.pyplot as plt

# 1. Read stepped LTspice file into a dictionary {Vg: (vds_array, id_array)}
steps, vg = {}, None
for line in open('s3_data.csv'):
    if "Step Information" in line:
        part = line.split("Vg=")[1].split()[0]
        vg = float(part[:-1]) * (1e-3 if part[-1] == 'm' else 1e-6) if part[-1] in 'mu' else float(part)
        steps[vg] = [[], []]
    elif vg is not None:
        parts = line.replace(',', ' ').split()
        if len(parts) >= 2 and parts[0][0].isdigit():
            steps[vg][0].append(float(parts[0]))
            steps[vg][1].append(float(parts[1]))

# 2. Compute gds and ro at saturation (last point of VGS = 1.5 V)
vds, ids = np.array(steps[1.5])
gds = np.gradient(ids, vds)[-1]
ro = 1.0 / gds
ro_norm = ro * 1e-3  # kOhm * um (since W = 1 um)

# 3. Plot all curves & annotate
plt.figure(figsize=(10, 6))
for v, (x, y) in sorted(steps.items()):
    plt.plot(x, np.array(y) * 1e6, label=f'$V_{{GS}} = {v}$ V', linewidth=2)

plt.annotate(
    f'Sat Point ($V_{{DS}}=1.2$V)\n$g_{{ds}} = {gds:.4e}$ S\n$r_o = 1/g_{{ds}} = {ro:.1f}\\;\\Omega$\n$r_o \\cdot W = {ro_norm:.2f}$ k$\\Omega\\cdot\\mu$m',
    xy=(vds[-1], ids[-1] * 1e6), xytext=(vds[-1] - 0.55, ids[-1] * 1e6 - 350),
    arrowprops=dict(facecolor='black', shrink=0.05, width=1, headwidth=6),
    fontsize=10, fontweight='bold', bbox=dict(boxstyle="round,pad=0.3", fc="yellow", alpha=0.6)
)

plt.title('$I_D - V_D$ Output Characteristics with $g_{ds}$ and $r_o$ on Graph', fontsize=13, fontweight='bold')
plt.xlabel('$V_{DS}$ (V)'); plt.ylabel('$I_D$ ($\\mu$A/$\\mu$m)')
plt.grid(True, linestyle='--', alpha=0.7); plt.legend(loc='upper left')
plt.tight_layout()
plt.savefig('output_characteristics_with_ro.png', dpi=300)
plt.show()
