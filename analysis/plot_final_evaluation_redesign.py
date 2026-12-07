"""Render a paper-style alternative to the approved Profile F figures."""
import argparse
from functools import partial
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import numpy as np

from analysis import plot_final_evaluation as original
from analysis.common.paired_metrics import cct_improvement, median_bootstrap_interval


SIZES = original.CHUNKS
SEEDS = original.SEEDS
SCENARIOS = original.SCENARIOS
TITLES = original.TITLES
CW, SHARED, SEPARATED = original.FINAL
ORIGINAL, EGRESS = original.ORIGINAL, original.EGRESS
ECMP_LOCAL = original.ECMP_LOCAL
NEUTRAL = "#343a40"
ECMP = "#687783"
SYMPHONY = "#a45818"
GATED = "#5464a2"
LOCAL = "#087c70"
POLICY_STYLES = ("-", "--")
POLICY_MARKERS = ("o", "s")
STYLE = {
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.labelsize": 11,
    "axes.titlesize": 12,
    "axes.titleweight": "normal",
    "axes.linewidth": .8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "xtick.direction": "out",
    "ytick.direction": "out",
    "legend.frameon": False,
    "legend.fontsize": 9,
    "pdf.fonttype": 42,
    "savefig.facecolor": "white",
}


def canvas(nrows, ncols, size, title="", sharey=False):
    fig, axes = plt.subplots(nrows, ncols, figsize=size, squeeze=False,
                             layout="constrained", sharey=sharey)
    if title:
        fig.suptitle(title, fontsize=13)
    return fig, axes


def caption(fig, text):
    fig.supxlabel(text, fontsize=9, color=NEUTRAL)


def scenarios(axes):
    return zip(axes.flat, SCENARIOS, TITLES)


def rule(ax):
    ax.axhline(0, color=".67", lw=.8, zorder=0)


def draw_series(ax, x, y, color, label, policy=0):
    ax.plot(x, y, color=color, label=label, linestyle=POLICY_STYLES[policy],
            marker=POLICY_MARKERS[policy], markersize=4.5, linewidth=1.6)


def bootstrap(values, draws):
    return np.median(values), *median_bootstrap_interval(np.asarray(values), draws)


def forest(ax, y, values, draws, color, marker="o"):
    middle, lo, hi = bootstrap(values, draws)
    ax.hlines(y, lo, hi, color=color, lw=1.5)
    ax.plot(middle, y, marker, color=color, ms=5)


def band(ax, x, values, draws, color, label, policy=0):
    middle, lo, hi = np.array([bootstrap(v, draws) for v in values]).T
    ax.fill_between(x, lo, hi, color=color, alpha=.11, linewidth=0)
    draw_series(ax, x, middle, color, label, policy)


def chunks(ax):
    ax.set_xticks(range(4), original.SIZE_LABELS)


def read(root, name):
    return original.rows(root, name)


def table(root, dataset, filename):
    return read(root, f"{dataset}/{filename}.csv")


def feedback_cct(gain, draws):
    fig, axes = canvas(2, 2, (7.6, 5.5), "Feedback separation", sharey=True)
    for ax, sc, title in scenarios(axes):
        rule(ax)
        for policy, t in enumerate((ORIGINAL, SHARED)):
            values = [gain(c, sc, t+"-separated", t) for c in SIZES]
            band(ax, range(4), values, draws, (SYMPHONY, LOCAL)[policy],
                 ("Original Symphony", "Local alpha")[policy], policy)
        chunks(ax)
        ax.set_title(title)
    axes[0, 0].legend(loc="best")
    fig.supylabel("CCT gain vs. same design with shared CE (%)")
    caption(fig, "Median and pointwise 95% paired bootstrap intervals · 10 seeds per setting")
    return fig


def notify(root):
    subset = [r for r in read(root, "mechanism-analysis/mark-provenance/pilot-summary.csv")
              if r["treatment"] == ORIGINAL]
    index = {r["scenario"]: r for r in subset}
    fig, axes = canvas(1, 2, (8, 3.3), "Symphony-only feedback and forwarding")
    bottom = np.zeros(4)
    for key, label, color in zip(("queue_only", "symphony_only", "both"),
                                 ("Queue only", "Symphony only", "Both"),
                                 (ECMP, SYMPHONY, LOCAL)):
        values = [int(index[s]["notify_"+key]) for s in SCENARIOS]
        axes[0, 0].bar(range(4), values, bottom=bottom, color=color, label=label)
        bottom += values
    axes[0, 0].set_ylabel("NOTIFYs")
    axes[0, 0].legend()
    values = [int(index[s]["sym_only_reroute_forwarded"]) for s in SCENARIOS]
    axes[0, 1].bar(range(4), values, color=SYMPHONY)
    axes[0, 1].set_ylabel("Forwarded reroutes")
    axes[0, 1].set_title("First candidate excluded by Symphony-only CE", fontsize=10)
    for ax in axes.flat:
        ax.set_xticks(range(4), ["Clean", "Hotspot", "Skew", "Both"])
    caption(fig, "Original combination with shared CE · 512 KiB · seed 1 · event counts")
    return fig


def marking_scope(root):
    data = read(root, "mechanism-analysis/mark-queues.csv")
    fig, axes = canvas(1, 1, (6, 2.8), "Queue state at Symphony marks")
    ax = axes[0, 0]
    for i, t in enumerate((ORIGINAL, ORIGINAL+"-separated")):
        selected = [r for r in data if r["treatment"] == t]
        n = sum(int(r["earlier_packets"]) == 0 for r in selected)
        share = 100*n/len(selected)
        ax.barh(i, share, color=SYMPHONY, height=.54)
        ax.barh(i, 100-share, left=share, color=LOCAL, height=.54)
        ax.text(share/2, i, f"{n:,}/{len(selected):,}  ({share:.1f}%)",
                ha="center", va="center", color="white")
    ax.set(yticks=[0, 1], yticklabels=["Shared CE", "Separated"], xlim=(0, 100),
           xlabel="Observed Symphony marks (%)")
    ax.invert_yaxis()
    ax.legend(handles=[Patch(color=SYMPHONY, label="No earlier packet queued"),
                       Patch(color=LOCAL, label="Earlier packet queued")],
              loc="lower center", bbox_to_anchor=(.5, 1), ncol=2)
    caption(fig, "Same-job, same-egress queue snapshots · clean · 4 MiB · seed 2")
    return fig


def alpha_trace(root):
    fig, axes = canvas(2, 2, (8, 5), "Alpha adaptation")
    data = read(root, "mechanism-analysis/alpha-windows/alpha-windows.csv")
    for j, seed in enumerate(("1", "3")):
        for mode, label, color, ls in (
            ("Original adaptation", "Switch-wide", GATED, "--"),
            ("Egress-aware adaptation", "Local", LOCAL, "-"),
        ):
            bins = {}
            for r in data:
                if (r["seed"], r["adaptation"]) == (seed, mode) and r["switch"] in ("12", "13"):
                    bins.setdefault(int(r["window"]), []).append(r)
            keys = sorted(bins)
            time = np.array(keys)*.1
            axes[0, j].step(time, [max(int(r["alpha_after"]) for r in bins[k]) for k in keys],
                            where="post", color=color, ls=ls, label=label)
            axes[1, j].plot(time, [100*sum(int(r["adaptive_numerator"]) for r in bins[k]) /
                                   max(1, sum(int(r["total"]) for r in bins[k])) for k in keys],
                            color=color, ls=ls, lw=.9)
        axes[0, j].set_title(f"Seed {seed}")
        axes[1, j].set_xlabel("Simulation time (ms)")
    axes[0, 0].set_ylabel("Peak ToR alpha")
    axes[1, 0].set_ylabel("Outpacing share (%)")
    axes[0, 0].legend()
    original.align_y(axes[0])
    original.align_y(axes[1])
    caption(fig, "4 MiB hotspot · shared CE · egress gate held fixed · 100 µs windows")
    return fig


def ablation(cct, chunk):
    fig, axes = canvas(1, 2, (8.7, 3.7), "ConWeave ablation", sharey=True)
    colors = (NEUTRAL, SYMPHONY, GATED, LOCAL)
    for i, suffix in enumerate(original.POLICIES):
        ax = axes[0, i]
        stages = (CW, ORIGINAL+suffix, EGRESS+suffix, SHARED+suffix)
        for j, (t, color) in enumerate(zip(stages, colors)):
            values = [np.median([cct[chunk,s,k,t] for k in SEEDS]) for s in SCENARIOS]
            ax.bar(np.arange(4)+(j-1.5)*.19, values, width=.17, color=color,
                   hatch=("//" if i and j else None), edgecolor="white", linewidth=.4)
        ax.set(title=("Shared CE", "Separated feedback")[i],
               xticks=range(4), xticklabels=["Clean", "Hotspot", "Skew", "Both"], ylim=(0,None))
    axes[0, 0].set_ylabel("Median CCT (ms)")
    axes[0, 0].set_ylim(0, axes[0, 0].get_ylim()[1] * 1.22)
    axes[0, 0].legend(loc="upper center", handles=[Patch(color=c,label=l) for c,l in zip(colors,
                      ("ConWeave","Original","Egress gate","Gate + local alpha"))], ncol=2)
    caption(fig, f"{original.SIZE_LABELS[SIZES.index(chunk)]} · 10 seeds per bar · paired intervals in supporting ablation")
    return fig


def mechanisms(root, metrics):
    raw = table(root,"main-evaluation","mechanism-metrics")
    data = {(r["scenario"], int(r["seed"]), r["treatment"]):r for r in raw if r["chunk"]=="2097152"}
    fig, axes = canvas(2, 2 if len(metrics)>2 else 1, (8, 5.2), "Local-alpha mechanism metrics")
    for ax, (key, label) in zip(axes.flat, metrics):
        for j, (t, color, hatch) in enumerate(((EGRESS,GATED,None),(EGRESS+"-separated",GATED,"//"),
                                               (SHARED,LOCAL,None),(SEPARATED,LOCAL,"//"))):
            values = [np.median([float(data[s,k,t][key]) for k in SEEDS]) for s in SCENARIOS]
            ax.bar(np.arange(4)+(j-1.5)*.19, values, width=.17, color=color,
                   hatch=hatch, edgecolor="white", linewidth=.5)
        ax.set(ylabel="Fabric utilization (%)" if key=="fabric_data_util_pct" else label, xticks=range(4), xticklabels=["Clean","Hotspot","Skew","Both"])
    for ax in list(axes.flat)[len(metrics):]:
        ax.set_axis_off()
    caption(fig, "2 MiB · median of 10 seeds · purple: switch-wide · teal: local · hatched: separated")
    return fig


def scaling(cct, ecmp=False):
    series = (("dcqcn",ECMP,"ECMP + DCQCN",0),("symphony",SYMPHONY,"Original Symphony",0),
              (ECMP_LOCAL,LOCAL,"Gated Symphony + local alpha",0)) if ecmp else (
              (CW,NEUTRAL,"ConWeave",0),(SHARED,LOCAL,"Local alpha · shared",0),
              (SEPARATED,LOCAL,"Local alpha · separated",1))
    fig,axes = canvas(2,2,(7.4,5.6),"Symphony with ECMP" if ecmp else "Final ConWeave combinations",sharey=True)
    for ax, sc, title in scenarios(axes):
        for t,color,label,policy in series:
            draw_series(ax,range(4),[np.median([cct[c,sc,s,t] for s in SEEDS]) for c in SIZES],color,label,policy)
        chunks(ax)
        ax.set_title(title)
    axes[0,0].legend()
    fig.supylabel("Median CCT (ms)")
    caption(fig,"Collective chunk size · 10 matched seeds per setting")
    return fig


def final_gains(gain, draws, ecmp=False):
    fig,axes = canvas(2,2,(7.7,5.5),"Paired CCT gains with ECMP" if ecmp else "Paired gains over standalone ConWeave",
                      sharey=True)
    contrasts = ((ECMP_LOCAL,"symphony",SYMPHONY,"vs. original Symphony"),
                 (ECMP_LOCAL,"dcqcn",ECMP,"vs. DCQCN")) if ecmp else (
                 (SHARED,CW,LOCAL,"Shared CE"),(SEPARATED,CW,LOCAL,"Separated"))
    for ax,sc,title in scenarios(axes):
        rule(ax)
        for i,(v,b,color,label) in enumerate(contrasts):
            band(ax,range(4),[gain(c,sc,v,b) for c in SIZES],draws,color,label,i)
        chunks(ax)
        ax.set_title(title)
    fig.supylabel("Paired CCT gain (%)")
    axes[0,0].legend()
    caption(fig,"Median and pointwise 95% paired bootstrap intervals · 10 seeds per setting")
    return fig


def sensitivity_data(root, name):
    main = {r["run_id"]: r for r in table(root,"main-evaluation","runs")}
    return table(root,name,"runs") + [main[r["run_id"]] for r in table(root,name,"reused-controls")]


def rank_delay(root, draws):
    data = {(int(r["chunk_bytes"]),r["scenario"],r["treatment"],int(r["seed"]),int(r["rank_delay_us"])):
            int(r["cct_ns"])/1e6 for r in sensitivity_data(root,"rank-delay")}
    fig,axes = canvas(1,2,(8,4.6),"Rank-delay sensitivity",sharey=True)
    labels = ["ConWeave","Local alpha · shared","Local alpha · separated"]
    for ax,sc,title in zip(axes.flat,SCENARIOS[2:],TITLES[2:]):
        base_row = 0
        ax.axvline(0,color=".67",lw=.8)
        for chunk,d,n in zip(SIZES[1:],(500,1000,2000),(3,3,10)):
            for i,t in enumerate((CW,SHARED,SEPARATED)):
                color = (NEUTRAL,LOCAL,LOCAL)[i]
                marker = ("o","o","s")[i]
                values = [data[chunk,sc,t,s,d]-data[chunk,sc,t,s,250] for s in range(1,n+1)]
                y = base_row+i*.28
                ax.scatter(values,np.full(n,y),marker=marker,color=color,s=13,alpha=.27)
                if n == 10:
                    forest(ax,y,values,draws,color,marker)
                else:
                    ax.plot(np.median(values),y,marker,color=color,ms=5)
            base_row += 1.15
        ax.set(title=title,xlabel="Long minus short CCT (ms)",
               yticks=np.arange(3)*1.15+.28,
               yticklabels=["1 MiB · 500 µs","2 MiB · 1,000 µs","4 MiB · 2,000 µs"])
    axes[0,0].set_ylim(3.03, -.72)
    limits = [a.get_xlim() for a in axes.flat]
    for ax in axes.flat:
        ax.set_xlim(min(lo for lo,_ in limits),max(hi for _,hi in limits))
    handles = [Line2D([],[],linestyle="none",marker=m,color=c,label=l)
               for m,c,l in zip(("o","o","s"),(NEUTRAL,LOCAL,LOCAL),labels)]
    axes[0, 1].legend(handles=handles, loc="upper right", fontsize=8)
    caption(fig,"Baseline: 250 µs · points: seeds · 3 pairs at 1/2 MiB; 10 and 95% paired CI at 4 MiB")
    return fig


def background_volume(root, draws):
    data = {(int(r["background_mib_per_flow"]),r["treatment"],int(r["seed"])):int(r["cct_ns"])/1e6
            for r in sensitivity_data(root,"background-volume")}
    fig,axes = canvas(1,2,(8.4,3.8),"Background-volume sensitivity")
    volumes = (4,8,16)
    for i,t in enumerate((CW,SHARED,SEPARATED)):
        color = (NEUTRAL,LOCAL,LOCAL)[i]
        label = ("ConWeave","Shared CE","Separated")[i]
        draw_series(axes[0,0],volumes,[np.median([data[v,t,s] for s in SEEDS]) for v in volumes],color,label,i==2)
        if i:
            band(axes[0,1],volumes,[[cct_improvement(data[v,t,s],data[v,CW,s]) for s in SEEDS]
                                    for v in volumes],draws,color,label,i==2)
    rule(axes[0,1])
    axes[0,0].set_ylabel("Median CCT (ms)")
    axes[0,1].set_ylabel("Paired CCT gain vs. ConWeave (%)")
    for ax in axes.flat:
        ax.set(xlabel="Background MiB per flow",xticks=volumes)
    axes[0,0].legend()
    caption(fig,"Hotspot only · 4 MiB collective chunks · 10 seeds · shading: pointwise 95% paired CI")
    return fig


def paired_ablation(gain,draws,suffix):
    fig,axes = canvas(2,2,(8,5.6),"Paired ablation · "+("separated feedback" if suffix else "shared CE"),sharey=True)
    stages = (CW,ORIGINAL+suffix,EGRESS+suffix,SHARED+suffix)
    for ax,sc,title in scenarios(axes):
        rule(ax)
        for i,(v,b) in enumerate(zip(stages[1:],stages)):
            band(ax,range(4),[gain(c,sc,v,b) for c in SIZES],draws,
                 (SYMPHONY,GATED,LOCAL)[i],("Add Symphony","Gate marks","Adapt locally")[i])
        ax.set_title(title)
        chunks(ax)
    axes[0,0].legend()
    fig.supylabel("Paired CCT gain vs. preceding stage (%)")
    caption(fig,"10 matched seeds per setting · shading: pointwise 95% paired bootstrap interval")
    return fig


def scaling_metric(root,key,label):
    data={(int(r["chunk"]),r["scenario"],int(r["seed"]),r["treatment"]):r[key]
          for r in table(root,"main-evaluation","mechanism-metrics")}
    label = "Fabric utilization (%)" if key == "fabric_data_util_pct" else label
    fig,axes=canvas(2,2,(7.7,5.4),label,sharey=True)
    for ax,sc,title in scenarios(axes):
        for t,color,name,policy in ((CW,NEUTRAL,"ConWeave",0),(EGRESS,GATED,"Switch-wide · shared",0),
                                     (EGRESS+"-separated",GATED,"Switch-wide · separated",1),
                                     (SHARED,LOCAL,"Local · shared",0),(SEPARATED,LOCAL,"Local · separated",1)):
            points=[]
            for c in SIZES:
                values=[float(data[c,sc,s,t]) for s in SEEDS if data[c,sc,s,t]]
                points.append(np.median(values) if values else np.nan)
            draw_series(ax,range(4),points,color,name,policy)
        ax.set_title(title)
        chunks(ax)
    axes[0,0].legend(fontsize=7.5)
    fig.supylabel(label)
    caption(fig,"Median per-run metric · 10 matched seeds per setting")
    return fig


def overview(root):
    fig = reused(original.overview, "CCT across all ten treatments · ten seeds per point", root)
    colors = (ECMP, SYMPHONY, NEUTRAL, SYMPHONY, SYMPHONY,
              GATED, GATED, LOCAL, LOCAL, LOCAL)
    styles = (":", ":", "-", "-", "--", "-", "--", "-", "--", "-.")
    for ax in fig.axes:
        for line, color, style in zip(ax.lines, colors, styles):
            line.set(color=color, linestyle=style)
    fig.axes[0].legend(fontsize=7, ncols=2, loc="upper left")
    return fig


def reused(render,title,*args):
    """Keep established trace panels, with the shared lighter presentation."""
    fig=render(*args)
    fig.suptitle(title,fontsize=13,weight="normal")
    for ax in fig.axes:
        ax.grid(False)
        ax.spines[["top","right"]].set_visible(False)
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data",type=Path,default=Path("results/final-evaluation"))
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    root=args.data
    out=args.output or root/"figures-redesigned"
    cct={(int(r["chunk_bytes"]),r["scenario"],int(r["seed"]),r["treatment"]):float(r["cct_ms"])
         for r in table(root,"main-evaluation","per-seed-cct")}
    if len(cct)!=1600:
        raise ValueError("Expected 1,600 unique main matrix cases")
    draws=np.random.default_rng(20261128).integers(0,len(SEEDS),size=(10000,len(SEEDS)))
    def gain(c,sc,v,b):
        return [cct_improvement(cct[c,sc,s,v],cct[c,sc,s,b]) for s in SEEDS]
    figures={
        "main/01-standalone-validation":partial(reused,original.setup,"Standalone validation · two flows, seed 1",root),
        "main/02a-feedback-cct":partial(feedback_cct,gain,draws),
        "main/02b-notify-and-forwarding":partial(notify,root),
        "main/03a-marking-scope":partial(marking_scope,root),
        "main/03b-alpha-adaptation":partial(alpha_trace,root),
        "main/04-conweave-ablation-4MiB":partial(ablation,cct,4194304),
        "main/05a-mechanisms-marking-and-service":partial(mechanisms,root,tuple(original.MECHANISMS[i] for i in (0,2,4,5))),
        "main/05b-mechanisms-overlap-and-rate-cuts":partial(mechanisms,root,tuple(original.MECHANISMS[i] for i in (1,3))),
        "main/06a-final-cct-scaling":partial(scaling,cct),
        "main/06b-final-paired-cct":partial(final_gains,gain,draws),
        "main/07-modified-symphony-ecmp":partial(scaling,cct,ecmp=True),
        "main/08a-rank-delay":partial(rank_delay,root,draws),
        "main/08b-background-volume":partial(background_volume,root,draws),
        "appendix/A1-overall-cct":partial(overview,root),
        "appendix/A2-crossed-sensitivity":partial(reused,original.crossed,"Crossed sensitivity · ten seeds · 95% paired interaction intervals",root),
        "appendix/A4-voq-delivery":partial(reused,original.ordering,"Early VOQ expiry · shared CE, 512 KiB, seed 5",root),
        "appendix/A5-historical-figure4a":partial(reused,original.figure4,"Standalone Figure 4(a) · dedicated rails, seed 1",root),
        "support/ablation-paired-shared":partial(paired_ablation,gain,draws,""),
        "support/ablation-paired-separated":partial(paired_ablation,gain,draws,"-separated"),
        "support/ecmp-paired-cct":partial(final_gains,gain,draws,ecmp=True),
        "support/paired-mechanism-deltas":partial(reused,original.mechanism,"Local minus switch-wide adaptation · 2 MiB · paired 95% intervals",root,draws),
    }
    for chunk in SIZES[:-1]:
        figures[f"support/ablation-absolute-{chunk}B"]=partial(ablation,cct,chunk)
    metrics=original.MECHANISMS + (("median_last_cnp_to_ack_ms","Last CNP to ACK (ms)"),
                                   ("queue_marks","Queue ECN marks"),
                                   ("forwarded_reroutes","Forwarded reroutes"))
    for key,label in metrics:
        figures[f"appendix/A3-{key}"]=partial(scaling_metric,root,key,label)
    with plt.rc_context(STYLE):
        for name,render in figures.items():
            output=out/name
            output.parent.mkdir(parents=True,exist_ok=True)
            fig=render()
            for ext in ("pdf","png"):
                fig.savefig(output.with_suffix("."+ext),dpi=240)
            plt.close(fig)


if __name__=="__main__":
    main()
