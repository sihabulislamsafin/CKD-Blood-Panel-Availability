"""Show five-bin calibration and its supporting counts for each primary run."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

from experiments import MODELS


def plot_calibration(bins, path):
    frame = bins.query("study == 'standard' and split_seed == 42")
    fig, axes = plt.subplots(2, 3, figsize=(11.4, 7.5))
    fig.subplots_adjust(left=.11, right=.985, top=.82, bottom=.16, wspace=.27, hspace=.66)
    fig.suptitle("CKD probability calibration with and without blood counts",
                 x=.075, y=.979, ha="left", fontsize=17, fontweight="bold")
    fig.text(.075, .925, "400 held-out records  •  Five shared folds  •  Split seed 42", fontsize=11, color="#415256")
    titles = {"A": "A   Recorded inputs", "B": "B   Panel masked", "C": "C   Reduced model"}
    for i, model in enumerate(MODELS):
        for j, condition in enumerate("ABC"):
            ax = axes[i, j]
            vals = frame[(frame.model == model) & (frame.condition == condition)].sort_values("bin")
            nonempty = vals[vals.n > 0]
            color = ["#23624f", "#a3492e", "#285b87"][j]
            ax.plot([0,1], [0,1], linestyle="--", lw=1, color="#79888c", zorder=1)
            ax.scatter(nonempty.mean_probability, nonempty.observed_fraction, s=49, color=color,
                       edgecolor="white", linewidth=.55, zorder=3, clip_on=False)
            ax.set(xlim=(0, 1), ylim=(0, 1), xticks=[0,.25,.5,.75,1], yticks=[0,.5,1])
            ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
            ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
            if j == 0:
                ax.set_ylabel(model + "\nObserved CKD fraction", fontsize=10.5, labelpad=9)
            if i == 0:
                ax.set_title(titles[condition], fontsize=12, fontweight="bold", pad=11)
            ax.tick_params(labelsize=8.5, length=3, color="#9da8aa")
            ax.grid(alpha=.18, lw=.6)
            ax.spines[["top", "right"]].set_visible(False)
            ax.spines[["bottom", "left"]].set_color("#aeb8ba")
            counts = "   ".join(str(x) for x in vals.n)
            ax.text(.5, -.25, f"Bin counts   {counts}", transform=ax.transAxes,
                    ha="center", fontsize=9, color="#36444a")
    fig.text(.54,.061,"Mean predicted probability of CKD",ha="center",fontsize=11)
    fig.text(.075,.023,"Counts run left to right in 20-percentage-point bins. Each dot represents a nonempty bin. The dashed line marks perfect calibration.",
             color="#415256",fontsize=9)
    fig.savefig(path, dpi=150, facecolor="white")
    plt.close(fig)
