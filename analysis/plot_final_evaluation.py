"""Render the approved main and appendix figures from the curated evaluation."""
import argparse
import csv
from functools import partial
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

from analysis.common.paired_metrics import cct_improvement, median_bootstrap_interval
from analysis.plot_profile_f_matrix import CHUNKS, SIZE_LABELS, SEEDS


SCENARIOS = ("clean", "hotspot", "skew", "both")
TITLES = ("Clean", "Hotspot", "Rank skew", "Hotspot + skew")
CW = "conweave"
ORIGINAL = CW + "-symphony"
EGRESS = ORIGINAL + "-egress"
LOCAL = EGRESS + "-alpha"
SEPARATED = LOCAL + "-separated"
ECMP_LOCAL = "symphony-egress-alpha"
POLICIES = ("", "-separated")
FINAL = (CW, LOCAL, SEPARATED)
FINAL_LABELS = ("ConWeave", "Local alpha · shared", "Local alpha · separated")
COLORS = ("#303640", "#007a91", "#a63e78", "#a65a12", "#4e7b39")
MARKERS = ("o", "s", "D", "^", "v")


def rows(root, relative):
    with (root / relative).open(newline="") as stream:
        return list(csv.DictReader(stream))


def panels(nrows, ncols, title, note, size):
    fig, axes = plt.subplots(nrows, ncols, figsize=size, squeeze=False, layout="constrained")
    fig.suptitle(title + "\n" + note, fontsize=15, weight="bold")
    for ax in axes.flat:
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=.19)
    return fig, axes


def interval(ax, x, values, draws, style=0, label=None):
    center = np.median(values)
    lo, hi = median_bootstrap_interval(np.asarray(values), draws)
    ax.vlines(x, lo, hi, color=COLORS[style], lw=1.4)
    ax.plot(x, center, MARKERS[style], color=COLORS[style], label=label, ms=5)


def legend(ax, labels, styles=None):
    indices = range(len(labels)) if styles is None else styles
    handles = [Line2D([], [], marker=MARKERS[i], color=COLORS[i], linestyle="none")
               for i in indices]
    ax.legend(handles, labels, frameon=False, fontsize=8)


def align_y(axes):
    axes = list(axes)
    limits = [ax.get_ylim() for ax in axes]
    for ax in axes:
        ax.set_ylim(min(lo for lo, _ in limits), max(hi for _, hi in limits))


def chunk_axis(ax):
    ax.set_xticks(range(4), SIZE_LABELS, fontsize=8)


def comparisons(ax, scenario, contrasts, gains, draws):
    ax.axhline(0, color=".45", ls="--", lw=.8)
    for x, chunk in enumerate(CHUNKS):
        for i, (variant, baseline) in enumerate(contrasts):
            offset = (i - (len(contrasts) - 1) / 2) * .17
            interval(ax, x + offset, gains(chunk, scenario, variant, baseline), draws, i)
    chunk_axis(ax)


def setup(root):
    fig, axes = panels(1, 3, "Standalone Symphony validation and Profile F",
                       "Two 16 MiB flows, 10 Gb/s shared egress · one seed", (12.6, 4))
    for ax, mode, title in zip(axes.flat, ("baseline", "symphony"), ("DCQCN", "Original Symphony")):
        data = rows(root, f"implementation-validation/two-flow/{mode}_throughput.csv")
        for i, who in enumerate(("leading", "lagging")):
            ax.step([float(r["bin_start_ms"]) for r in data], [float(r[f"{who}_gbps"]) for r in data],
                    where="post", color=COLORS[i], label=who.title())
        ax.set(title=title, xlabel="Time since first start (ms)", xlim=(0, 40), ylim=(0, 10.5))
    axes[0, 0].set_ylabel("Payload throughput (Gb/s)")
    axes[0, 0].legend(frameon=False)
    ax = axes[0, 2]
    ax.axis("off")
    ax.set(xlim=(0, 1), ylim=(0, 1), title="Profile F · 10 Gb/s links")
    for x, role in ((.23, "ToR 12"), (.77, "ToR 13")):
        for y in (.79, .56):
            ax.plot([.5, x], [y, .34], color=".45", lw=1)
        ax.text(x, .34, role, ha="center", bbox={"fc":"white", "ec":".5"})
    for y, name, color in ((.79, "Spine 14 · pinned hotspot", COLORS[3]),
                           (.56, "Spine 15 · alternate", COLORS[1])):
        ax.text(.5, y, name, ha="center", color=color, bbox={"fc":"white", "ec":color}, fontsize=8)
    ax.plot([.23,.5,.77],[.34,.79,.34], color=COLORS[3], ls="--", lw=1.7, zorder=1)
    ax.text(.23,.255,"Hosts 0–3",ha="center",fontsize=8)
    ax.text(.77,.255,"Hosts 4–7",ha="center",fontsize=8)
    ax.text(.5,.185,"Ring: 0 → 4 → 1 → 5 → 2 → 6 → 3 → 7 → 0\n"
            "Rank 1 (host 4): 250 µs skew when enabled",ha="center",fontsize=8)
    ax.text(.5,.045,"Queue / Symphony CE → DCQCN\nConWeave NOTIFY: shared CE or CE with queue cause",
            ha="center",fontsize=8)
    return fig


def feedback(root, gains, draws):
    fig, axes = panels(2, 3, "Feedback separation changes routing; CCT gains are mixed",
                       "Original combinations · paired seeds 1–10 · 95% pointwise intervals", (11, 6))
    for i, (sc, title) in enumerate(zip(SCENARIOS, TITLES)):
        ax = axes[i//2, i%2]
        comparisons(ax, sc, [(ORIGINAL+"-separated", ORIGINAL)], gains, draws)
        ax.set(title=title, ylabel="CCT gain from separation (%)")
    data = [r for r in rows(root,"mechanism-analysis/mark-provenance/pilot-summary.csv")
            if r["treatment"] == ORIGINAL]
    ax = axes[0, 2]
    categories = ("queue_only", "symphony_only", "both")
    counts = [sum(int(r["notify_"+k]) for r in data) for k in categories]
    ax.bar(["Queue","Symphony","Both"], counts, color=COLORS[:3])
    for i,v in enumerate(counts):
        ax.text(i,v,str(v),ha="center",va="bottom")
    ax.set(title="Pilot NOTIFY causes", ylabel="Events", ylim=(0,max(counts)*1.16))
    ax = axes[1,2]
    ax.axis("off")
    ax.text(.05,.75,f"{sum(int(r['sym_only_reroute_forwarded']) for r in data)} forwarded reroutes",
            weight="bold", transform=ax.transAxes)
    ax.text(.05,.62,"First candidate excluded by\nSymphony-only feedback\n\n512 KiB · seed 1 · four scenarios",
            va="top", transform=ax.transAxes)
    return fig


def diagnostics(root):
    fig, axes = panels(2, 3, "Why gate marking and adapt to local competition?",
                       "Selected Profile F traces · 4 MiB · descriptive counts and windows", (12,6))
    queue = rows(root,"mechanism-analysis/mark-queues.csv")
    ax = axes[0,0]
    for i,t in enumerate((ORIGINAL, ORIGINAL+"-separated")):
        subset = [r for r in queue if r["treatment"] == t]
        empty = sum(int(r["earlier_packets"]) == 0 for r in subset)
        pct = 100 * empty / len(subset)
        ax.bar(i,pct,color=COLORS[3])
        ax.bar(i,100-pct,bottom=pct,color=COLORS[1])
        ax.text(i,pct/2,f"{empty:,}/{len(subset):,}",ha="center",color="white")
    ax.set(xticks=[0,1],xticklabels=["Shared","Separated"],ylim=(0,100),
           ylabel="Symphony marks (%)",title="Clean · seed 2")
    axes[1,0].axis("off")
    axes[1,0].text(.02,.85,"Orange: no earlier same-job packet queued\non the marked egress.\n\n"
                   "Teal: at least one earlier packet queued.\n\n"
                   "The snapshot measures queued demand.",va="top",fontsize=9)
    window = rows(root,"mechanism-analysis/alpha-windows/alpha-windows.csv")
    for j,seed in enumerate(("1","3"),1):
        for i,mode in enumerate(("Original adaptation","Egress-aware adaptation")):
            groups = {}
            for row in window:
                if row["seed"] == seed and row["adaptation"] == mode and row["switch"] in ("12","13"):
                    groups.setdefault(int(row["window"]),[]).append(row)
            times = sorted(groups)
            label = ("Switch-wide alpha","Local alpha")[i]
            axes[0,j].step(np.array(times)*.1,[max(int(r["alpha_after"]) for r in groups[x]) for x in times],
                           where="post",color=COLORS[i],label=label)
            axes[1,j].plot(np.array(times)*.1,[100*sum(int(r["adaptive_numerator"]) for r in groups[x])/
                            max(1,sum(int(r["total"]) for r in groups[x])) for x in times],color=COLORS[i],lw=.9)
        axes[0,j].set(title=f"Hotspot · seed {seed}",ylabel="Peak ToR alpha")
        axes[1,j].set(xlabel="Simulation time (ms)",ylabel="Adaptive outpacing share (%)")
    axes[0,1].legend(frameon=False,fontsize=8)
    return fig


def ablation(gains, draws):
    fig, axes = panels(2, 4, "ConWeave ablation by feedback policy",
                       "Each stage versus its predecessor · ten paired seeds", (13, 6))
    for i, suffix in enumerate(POLICIES):
        ladder = [CW, ORIGINAL+suffix, EGRESS+suffix, LOCAL+suffix]
        steps = list(zip(ladder[1:], ladder))
        for j, sc in enumerate(SCENARIOS):
            ax = axes[i,j]
            comparisons(ax, sc, steps, gains, draws)
            ax.set_title(f"{TITLES[j]} · {('shared', 'separated')[i]}",fontsize=10)
        axes[i,0].set_ylabel("Paired CCT gain (%)")
    align_y(axes.flat)
    legend(axes[0,3],["Add original Symphony","Gate marking","Adapt locally"])
    return fig


MECHANISMS = (
    ("peak_tor_alpha","Peak ToR alpha (unitless)"),
    ("mean_steps","Mean active logical steps"),
    ("symphony_marks","Symphony marks (events)"),
    ("collective_rate_cuts","Sender rate cuts (events)"),
    ("sender_pacing_gbps","Sender pacing (Gb/s)"),
    ("fabric_data_util_pct","Fabric utilization (percentage points)"),
)


def mechanism(root, draws, appendix=False):
    data = {(int(r["chunk"]),r["scenario"],int(r["seed"]),r["treatment"]):r
            for r in rows(root,"main-evaluation/mechanism-metrics.csv")}
    if appendix:
        metrics = MECHANISMS + (("median_last_cnp_to_ack_ms","Last CNP to ACK (ms)"),
                                ("queue_marks","Queue marks (events)"),
                                ("forwarded_reroutes","Forwarded reroutes"))
        fig, axes = panels(3,3,"Mechanisms across collective chunk sizes",
                           "Median per-run metrics · scenario facets within each metric", (13,9))
        for ax,(key,title) in zip(axes.flat,metrics):
            inset_axes = [ax.inset_axes([.10 + j%2*.48,.57-j//2*.50,.36,.33]) for j in range(4)]
            ax.set_axis_off()
            ax.set_title(title, fontsize=10)
            for j,(small,sc) in enumerate(zip(inset_axes,SCENARIOS)):
                for i,t in enumerate((CW, EGRESS, EGRESS+"-separated", LOCAL, SEPARATED)):
                    ys = []
                    for chunk in CHUNKS:
                        vals = [float(data[chunk,sc,s,t][key]) for s in SEEDS if data[chunk,sc,s,t][key]]
                        ys.append(np.median(vals) if vals else np.nan)
                    small.plot(range(4),ys,color=COLORS[i],lw=1)
                small.set_title(TITLES[j],fontsize=6)
                small.set_xticks(range(4),["½","1","2","4"],fontsize=6)
                small.tick_params(axis="y",labelsize=6)
        fig.supxlabel("Chunk size (MiB) · lines: gray ConWeave, teal/pink switch-wide, orange/green local")
        return fig
    fig, axes = panels(2,3,"How same-egress adaptation changes marking and service",
                       "2 MiB · local minus switch-wide alpha · ten paired seeds", (12,6))
    for ax,(key,title) in zip(axes.flat,MECHANISMS):
        ax.axhline(0,color=".45",ls="--",lw=.8)
        for x,sc in enumerate(SCENARIOS):
            for i,suffix in enumerate(POLICIES,1):
                values = [float(data[2097152,sc,s,LOCAL+suffix][key])-
                          float(data[2097152,sc,s,EGRESS+suffix][key]) for s in SEEDS]
                interval(ax,x+(i-1.5)*.21,values,draws,i)
        ax.set(title=title,xticks=range(4),xticklabels=["Clean","Hotspot","Skew","Both"])
    legend(axes[0,2],["Shared CE","Separated"],[1,2])
    return fig


def final_comparison(cct,gains,draws):
    fig, axes = panels(2,4,"Final local-alpha variants versus standalone ConWeave",
                       "Median CCT and paired gains · all conditions · ten seeds", (14,6))
    for j,sc in enumerate(SCENARIOS):
        ax=axes[0,j]
        for i,t in enumerate(FINAL):
            ax.plot(range(4),[np.median([cct[c,sc,s,t] for s in SEEDS]) for c in CHUNKS],
                    color=COLORS[i],marker=MARKERS[i],lw=1.7)
        ax.set_title(TITLES[j])
        chunk_axis(ax)
        comparisons(axes[1,j],sc,[(LOCAL,CW),(SEPARATED,CW),(SEPARATED,LOCAL)],gains,draws)
    align_y(axes[0])
    align_y(axes[1])
    axes[0,0].set_ylabel("Median CCT (ms)")
    axes[1,0].set_ylabel("Paired CCT gain (%)")
    legend(axes[0,3],FINAL_LABELS)
    legend(axes[1,3],["Shared vs ConWeave","Separated vs ConWeave","Separated vs shared"])
    return fig


def ecmp(gains,draws):
    fig,axes=panels(1,2,"Modified Symphony also improves CCT under ECMP",
                    "Egress gate and local alpha change together · ten paired seeds", (10,4))
    for ax,baseline,title in zip(axes.flat,("symphony","dcqcn"),("vs original Symphony","vs DCQCN")):
        ax.axhline(0,color=".45",ls="--",lw=.8)
        for x,c in enumerate(CHUNKS):
            for i,sc in enumerate(SCENARIOS):
                interval(ax,x+(i-1.5)*.16,gains(c,sc,ECMP_LOCAL,baseline),draws,i)
        ax.set(title=title,ylabel="Paired CCT gain (%)")
        chunk_axis(ax)
    align_y(axes.flat)
    legend(axes[0,0],TITLES)
    return fig


def sensitivity(root,draws):
    main={r["run_id"]:r for r in rows(root,"main-evaluation/runs.csv")}
    def joined(study):
        return rows(root,f"{study}/runs.csv")+[
            main[r["run_id"]] for r in rows(root,f"{study}/reused-controls.csv")]
    delay={(int(r["chunk_bytes"]),r["scenario"],r["treatment"],int(r["seed"]),int(r["rank_delay_us"])):int(r["cct_ns"])/1e6
           for r in joined("rank-delay")}
    volume={(int(r["background_mib_per_flow"]),r["treatment"],int(r["seed"])):int(r["cct_ns"])/1e6
            for r in joined("background-volume")}
    fig,axes=panels(1,3,"Sensitivity to rank delay and background volume",
                    "One perturbation varied at a time · paired seeds", (13,4.3))
    for ax,sc,title in zip(axes.flat,SCENARIOS[2:],TITLES[2:]):
        ax.axhline(0,color=".45",ls="--",lw=.8)
        for x,(c,d,n) in enumerate(zip(CHUNKS[1:],(500,1000,2000),(3,3,10))):
            for i,t in enumerate(FINAL):
                xpos=x+(i-1)*.22
                values=[delay[c,sc,t,s,d]-delay[c,sc,t,s,250] for s in range(1,n+1)]
                ax.scatter([xpos]*n,values,color=COLORS[i],alpha=.27,s=12)
                if n==10:
                    interval(ax,xpos,values,draws,i)
                else:
                    ax.plot(xpos,np.median(values),MARKERS[i],color=COLORS[i],ms=5)
        ax.set(title=title,ylabel="Long minus short delay CCT (ms)",
               xticks=range(3),xticklabels=["1 MiB\n500 µs","2 MiB\n1,000 µs","4 MiB\n2,000 µs"],
               xlabel="Chunk · long delay (short = 250 µs)")
    align_y(axes[0,:2])
    legend(axes[0,0],FINAL_LABELS)
    ax=axes[0,2]
    ax.axhline(0,color=".45",ls="--",lw=.8)
    for x,v in enumerate((4,8,16)):
        for i,t in enumerate(FINAL[1:],1):
            vals=[cct_improvement(volume[v,t,s],volume[v,CW,s]) for s in SEEDS]
            interval(ax,x+(i-1.5)*.19,vals,draws,i)
    ax.set(title="Hotspot only · 4 MiB",ylabel="Paired CCT gain vs ConWeave (%)",
           xlabel="Background MiB per flow",xticks=range(3),xticklabels=[4,8,16])
    legend(ax,FINAL_LABELS[1:],[1,2])
    return fig


def overview(root):
    from analysis.plot_profile_f_matrix import MODES, LABELS, STYLES, COLORS as MATRIX_COLORS
    data={(int(r["chunk_bytes"]),r["scenario"],r["treatment"]):float(r["median_cct_ms"])
          for r in rows(root,"main-evaluation/median-cct.csv")}
    fig,axes=panels(2,2,"Profile F CCT across all ten treatments",
                    "Four scenarios · median of ten matched seeds", (10,7))
    for ax,sc,title in zip(axes.flat,SCENARIOS,TITLES):
        for t,label,color,ls in zip((*MODES,ECMP_LOCAL),(*LABELS,"ECMP + local alpha"),
                                    (*MATRIX_COLORS,"#d32b67"),(*STYLES,"-.")):
            ax.plot(range(4),[data[c,sc,t] for c in CHUNKS],color=color,ls=ls,marker="o",
                    ms=3,label=label)
        ax.set(title=title,ylabel="Median CCT (ms)")
        chunk_axis(ax)
    align_y(axes.flat)
    axes[0,0].legend(frameon=False,fontsize=6.8,ncol=2,loc="upper left")
    return fig


def crossed(root):
    data=rows(root,"crossed-sensitivity/paired-cct.csv")
    contrasts=rows(root,"crossed-sensitivity/contrasts.csv")
    fig,axes=panels(1,4,"Crossed delay and background-volume sensitivity",
                    "4 MiB · hotspot + skew · ten paired seeds", (12,4))
    for ax,t,title in zip(axes.flat,FINAL,FINAL_LABELS):
        for r in data:
            if r["treatment"]==t:
                ax.plot([0,1],[float(r[k]) for k in ("delay_effect_8_ms","delay_effect_16_ms")],
                        ".-",color=COLORS[1],alpha=.53)
        ax.axhline(0,color=".45",ls="--",lw=.8)
        ax.set(title=title,xticks=[0,1],xticklabels=["8 MiB","16 MiB"],xlabel="Background per flow")
    align_y(axes[0,:3])
    axes[0,0].set_ylabel("Long minus short delay CCT (ms)")
    ax=axes[0,3]
    ax.axvline(0,color=".45",ls="--",lw=.8)
    for i,t in enumerate(FINAL):
        r=next(r for r in contrasts if r["treatment"]==t and r["contrast"]=="interaction")
        ax.hlines(i,float(r["ci_low_ms"]),float(r["ci_high_ms"]),color=COLORS[i])
        ax.plot(float(r["median_ms"]),i,MARKERS[i],color=COLORS[i])
    ax.set(title="Paired interaction",xlabel="Change in delay effect (ms)",yticks=range(3),
           yticklabels=["ConWeave","Shared","Separated"])
    return fig


def ordering(root):
    data=rows(root,"implementation-validation/ordering/packet-timelines.csv")
    r=next(r for r in data if r["seed"]=="5" and r["scenario"]=="both" and r["treatment"]==ORIGINAL)
    fig,axes=panels(1,2,"Early VOQ expiry and receiver recovery",
                    "Selected original shared-CE event · seed 5 · 512 KiB", (11,4))
    events=[("expiry_ns","VOQ expiry"),("gap_receiver_ns","Receiver observes gap"),
            ("tail_dst_tor_ns","TAIL reaches ToR"),("missing_prefix_repaired_ns","Missing prefix repaired"),
            ("flushed_range_accepted_ns","Flushed range accepted"),("final_ack_ns","Final ACK")]
    ax=axes[0,0]
    for i,(k,_) in enumerate(events):
        ax.plot((int(r[k])-int(r["expiry_ns"]))/1000,i,"o",color=COLORS[1])
    ax.set(xlabel="Time from expiry (µs)",yticks=range(len(events)),yticklabels=[name for _,name in events])
    ax.invert_yaxis()
    axes[0,1].axis("off")
    axes[0,1].text(.05,.8,"Original 200-run matrix\n42 receiver gap notifications\n"
                    "15 timer flushes across 14 runs\n\nFive replays checked 570 QPs",
                    va="top",fontsize=12)
    return fig


def figure4(root):
    data=rows(root,"implementation-validation/figure4/figure4a_points.csv")
    ccts=rows(root,"implementation-validation/figure4/collectives.csv")
    fig,axes=panels(1,1,"Historical standalone Figure 4(a) reconstruction",
                    "Four dedicated-rail 32-rank rings · seed 1 · 8,000,000-byte chunks", (8,4))
    ax=axes[0,0]
    for i,(mode,name) in enumerate((("off","DCQCN"),("on","Adaptive Symphony"))):
        r=[r for r in data if r["mode"]==mode]
        s=next(r for r in ccts if r["mode"]==mode)
        ax.step([int(x["time_ns"])/1e6 for x in r],[int(x["active_steps"]) for x in r],
                where="post",color=COLORS[i],label=f"{name} · {int(s['cct_ns'])/1e9:.3f} s CCT")
    ax.set(xlabel="Time since collective start (ms)",ylabel="Active logical steps")
    ax.legend(frameon=False)
    return fig


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data",type=Path,default=Path("results/final-evaluation"))
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    root=args.data
    out=args.output or root/"figures"
    cct={(int(r["chunk_bytes"]),r["scenario"],int(r["seed"]),r["treatment"]):float(r["cct_ms"])
         for r in rows(root,"main-evaluation/per-seed-cct.csv")}
    if len(cct)!=1600:
        raise ValueError("Expected 1,600 unique main matrix cases")
    draws=np.random.default_rng(20261128).integers(0,len(SEEDS),size=(10000,len(SEEDS)))
    def gains(c,sc,v,b):
        return [cct_improvement(cct[c,sc,s,v],cct[c,sc,s,b]) for s in SEEDS]
    figures={
        "main/01-standalone-validation":partial(setup,root),
        "main/02-feedback-separation":partial(feedback,root,gains,draws),
        "main/03-design-diagnostics":partial(diagnostics,root),
        "main/04-conweave-ablation":partial(ablation,gains,draws),
        "main/05-local-alpha-mechanisms":partial(mechanism,root,draws),
        "main/06-final-versus-conweave":partial(final_comparison,cct,gains,draws),
        "main/07-modified-symphony-ecmp":partial(ecmp,gains,draws),
        "main/08-workload-sensitivity":partial(sensitivity,root,draws),
        "appendix/A1-overall-cct":partial(overview,root),
        "appendix/A2-crossed-sensitivity":partial(crossed,root),
        "appendix/A3-mechanism-scaling":partial(mechanism,root,draws,appendix=True),
        "appendix/A4-voq-delivery":partial(ordering,root),
        "appendix/A5-historical-figure4a":partial(figure4,root),
    }
    for name,render in figures.items():
        path=out/name
        path.parent.mkdir(parents=True,exist_ok=True)
        fig=render()
        for ext in ("pdf","png"):
            fig.savefig(path.with_suffix("."+ext),dpi=240)
        plt.close(fig)


if __name__=="__main__":
    main()
