from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import permutation_test

folder = Path(__file__).parent
data = pd.read_csv(folder / "tracks.csv", sep=";")
for column in ["position", "streams"]:
    data[column] = pd.to_numeric(data[column], errors="coerce")
data = data.dropna().drop_duplicates().sort_values("position")
data = data[data.streams >= 0]
if data.position.tolist() != list(range(1, 14)):
    raise ValueError("Проверь данные по 13 трекам альбома")

# Спирмен — корреляция Пирсона между рангами двух признаков.
ranks = data[["position", "streams"]].rank()
rho = ranks.position.corr(ranks.streams)
x = ranks.position.to_numpy() - ranks.position.mean()
y = ranks.streams.to_numpy() - ranks.streams.mean()


# При перестановках рангов знаменатель корреляции постоянен.
def statistic(values, axis):
    return np.sum(values * x, axis=axis)


test = permutation_test((y,), statistic, permutation_type="pairings",
                        alternative="two-sided", n_resamples=99999,
                        batch=1000, random_state=8)
print(f"Треков: {len(data)}, прослушиваний: {data.streams.sum()}")
print(f"Коэффициент Спирмена: {rho:.3f}, p = {test.pvalue:.4f}")
print("Отвергаем гипотезу о случайном порядке рангов." if test.pvalue < 0.05
      else "При уровне 0,05 значимой монотонной связи не обнаружено.")

fig, ax = plt.subplots(figsize=(11, 5.6), layout="constrained")
bars = ax.bar(data.position, data.streams / 1e6, color="#286863", width=0.72)
ax.bar_label(bars, fmt="%.1f", padding=4)
ax.set(xticks=data.position, xlabel="Номер трека в альбоме",
       ylabel="Прослушивания в Spotify, млн", ylim=(0, 100))
ax.set_title("Have a Nice Life  /  Deathconsciousness", loc="left",
             fontsize=18, weight="bold", pad=15)
ax.set_title("Kworb  ·  26.11.2026", loc="right", fontsize=10, pad=15)
ax.spines[["top", "right", "left"]].set_visible(False)
ax.set_axisbelow(True)
ax.grid(axis="y", alpha=0.2)
fig.savefig(folder / "streams.png", dpi=160)
