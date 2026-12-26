"""绘制三角色主配微贯通运行的电压与接口功率曲线。"""
import csv
import os
from pathlib import Path
import sys
root = Path(sys.argv[1])
os.environ.setdefault('MPLCONFIGDIR', str(root / 'mpl-cache'))
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
with (root / 'curves.csv').open() as stream:
    rows = list(csv.DictReader(stream))
t = [float(r['time_s']) / 60 for r in rows]
fig, axes = plt.subplots(3, 1, figsize=(9, 8), sharex=True)
axes[0].plot(t, [float(r['ts_vm_pu']) for r in rows], label='IEEE118 bus 118')
axes[0].plot(t, [float(r['dm_v1_pu']) for r in rows], label='Microgrid PCC phase A')
axes[0].set_ylabel('Voltage (pu)')
for key, axis, label in [('td_p_mw', axes[1], 'T-D P (MW)'), ('td_q_mvar', axes[1], 'T-D Q (Mvar)'),
                         ('dm_p_kw', axes[2], 'D-M P (kW)'), ('dm_q_kvar', axes[2], 'D-M Q (kvar)')]:
    axis.plot(t, [float(r[key]) for r in rows], label=label)
for axis in axes:
    axis.grid(alpha=.3)
    axis.legend()
axes[2].set_xlabel('Time (min)')
fig.tight_layout()
fig.savefig(root / 'comparison.svg')
plt.close(fig)
