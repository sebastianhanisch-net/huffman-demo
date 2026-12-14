"""Plotly-Abbildungen. Alle Achsen sind gesperrt (fixedrange), damit Touch-Geräte beim Scrollen nicht am Diagramm hängen bleiben.
Bäume: Tiefe senkrecht (Wurzel oben); Beschriftungen als Annotationen (kein Text-Trace)."""

import math

import plotly.graph_objects as go
from plotly.subplots import make_subplots

import huf_constants as C

FONT_NODE = dict(size=11)


def lock_axes(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _base(fig, height=360, legend=True):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=30, b=10), plot_bgcolor="rgba(0,0,0,0)", showlegend=legend,
                      legend=dict(orientation="h", y=-0.22))
    return lock_axes(fig)


def _tree_axes(fig):
    fig.update_xaxes(visible=False, fixedrange=True)
    fig.update_yaxes(visible=False, fixedrange=True)
    return fig


def _edge_trace(segments, color="rgba(128,128,128,0.8)"):
    xs, ys = [], []
    for (x0, y0, x1, y1) in segments:
        xs += [x0, x1, None]
        ys += [y0, y1, None]
    return go.Scatter(x=xs, y=ys, mode="lines", line=dict(color=color, width=1.5), hoverinfo="skip", showlegend=False)


def build_code_tree(tree: dict, p: list, lens: list):
    """Huffman-Baum (m <= 16): Blätter in Reihenfolge des Baums von links nach rechts, innere Knoten über ihren Kindern; Kante links = 0, rechts = 1 (Bit)."""
    children, weight, root = tree["children"], tree["weight"], tree["root"]
    m = len(p)
    pos, counter = {}, [0]

    def place(node, depth):
        if node in children:
            a, b = children[node]
            place(a, depth + 1)
            place(b, depth + 1)
            pos[node] = ((pos[a][0] + pos[b][0]) / 2.0, -depth)
        else:
            pos[node] = (float(counter[0]), -depth)
            counter[0] += 1

    place(root, 0)
    segs, annotations = [], []
    for node, (a, b) in children.items():
        for child, bit in ((a, "0"), (b, "1")):
            segs.append((pos[node][0], pos[node][1], pos[child][0], pos[child][1]))
            annotations.append(dict(x=(pos[node][0] + pos[child][0]) / 2, y=(pos[node][1] + pos[child][1]) / 2, text=bit, showarrow=False,
                                    bgcolor="rgba(255,255,255,0.88)", font=dict(size=10, color="#333")))
    fig = go.Figure(_edge_trace(segs))
    leaves = [x for x in pos if x not in children]
    fig.add_trace(go.Scatter(x=[pos[x][0] for x in leaves], y=[pos[x][1] for x in leaves], mode="markers", marker=dict(size=16, color=C.COLOR_PRIMARY),
                             hovertemplate=[f"Symbol {x + 1}: p = {p[x]:.4f}, Länge {lens[x]}<extra></extra>" for x in leaves], showlegend=False))
    inner = [x for x in pos if x in children]
    fig.add_trace(go.Scatter(x=[pos[x][0] for x in inner], y=[pos[x][1] for x in inner], mode="markers", marker=dict(size=9, color=C.COLOR_OTHER),
                             hovertemplate=[f"Gewicht {weight[x]:.4f}<extra></extra>" for x in inner], showlegend=False))
    for x in leaves:
        annotations.append(dict(x=pos[x][0], y=pos[x][1] - 0.32, text=f"s{x + 1}<br>{p[x]:.3f}".replace(".", ","), showarrow=False, font=FONT_NODE))
    fig.update_layout(annotations=annotations)
    depth = max(lens) if m > 1 else 0
    fig.update_yaxes(range=[-depth - 0.9, 0.5])
    fig.update_xaxes(range=[-0.7, max(1, counter[0] - 1) + 0.7])
    return _tree_axes(_base(fig, height=max(280, 90 * (depth + 1)), legend=False))


def build_length_chart(p: list, lens: list):
    """Wahrscheinlichkeit je Codewortlänge: Summe der p_i über alle Symbole dieser Länge (Hover: Zahl der Symbole)."""
    mass, count = {}, {}
    for pi, li in zip(p, lens):
        mass[li] = mass.get(li, 0.0) + pi
        count[li] = count.get(li, 0) + 1
    ls = sorted(mass)
    fig = go.Figure(go.Bar(x=[str(x) for x in ls], y=[mass[x] for x in ls], marker_color=C.COLOR_PRIMARY,
                           customdata=[count[x] for x in ls], hovertemplate="Länge %{x} Bit: %{customdata} Symbole, Wahrscheinlichkeit %{y:.4f}<extra></extra>"))
    fig.update_xaxes(title_text="Codewortlänge (Bit)")
    fig.update_yaxes(title_text="Summe der Wahrscheinlichkeiten")
    return _base(fig, height=300, legend=False)


def build_block_chart(rows: list, k: int):
    """R_k (Bit je Quellsymbol) und Schranke 1/k über k; logarithmische Achse, wenn alle R_k > 0."""
    xs = [r["k"] for r in rows]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=xs, y=[r["bound"] for r in rows], mode="lines", line=dict(color="rgba(128,128,128,0.9)", dash="dash"), name="Schranke 1/k"))
    fig.add_trace(go.Scatter(x=xs, y=[r["R"] for r in rows], mode="lines+markers", line=dict(color=C.COLOR_LINE, width=3), name="R_k",
                             hovertemplate="k = %{x}: R = %{y:.5f}<extra></extra>"))
    sel = rows[k - 1]
    fig.add_trace(go.Scatter(x=[sel["k"]], y=[sel["R"]], mode="markers", marker=dict(size=14, color=C.COLOR_PRIMARY, line=dict(width=2, color="white")),
                             name=f"gewähltes k = {k}", hoverinfo="skip"))
    if min(r["R"] for r in rows) > 1e-12:
        fig.update_yaxes(type="log")
    fig.update_xaxes(title_text="Blocklänge k (Quellsymbole je Block)", dtick=1)
    fig.update_yaxes(title_text="Redundanz R_k (Bit je Quellsymbol)")
    return _base(fig, height=340)


def build_rules_chart(summary: dict):
    """Mehraufwand der drei Regeln gegen das Optimum in Prozent (Mittel, Fehlerbalken = Standardfehler)."""
    rules = list(C.REGELN)
    fig = go.Figure(go.Bar(x=[C.RULE_LABEL[r] for r in rules], y=[100 * summary[r]["mean"] for r in rules], marker_color=[C.COLOR_RULES[r] for r in rules],
                           error_y=dict(type="data", array=[100 * summary[r]["se"] for r in rules], visible=True),
                           hovertemplate="%{x}: %{y:.1f} %<extra></extra>"))
    fig.update_yaxes(title_text="Mehraufwand gegen das Optimum (%)", rangemode="tozero")
    fig.update_xaxes(title_text="Wurzelregel")
    return _base(fig, height=320, legend=False)


def _bst_segments(nodes):
    depth_of = {key: depth for key, depth, _parent, _side in nodes}
    segs = []
    for key, depth, parent, _side in nodes:
        if parent >= 0:
            segs.append((parent, -depth_of[parent], key, -depth))
    return segs


def build_bst_trees(p: list, trees: dict):
    """Vier Suchbäume derselben Gewichte (n <= 31), Schlüssel waagerecht in Schlüsselordnung, Tiefe senkrecht; Knotengröße ~ Wurzel aus dem Gewicht.
    `trees`: Titel -> (Knoten, Kosten)."""
    titles = [f"{name}: {cost:.3f} Knoten" .replace(".", ",") for name, (_nodes, cost) in trees.items()]
    fig = make_subplots(rows=2, cols=2, subplot_titles=titles, vertical_spacing=0.12, horizontal_spacing=0.04)
    pmax = max(p)
    depth_all = 1
    for idx, (_name, (nodes, _cost)) in enumerate(trees.items()):
        row, col = idx // 2 + 1, idx % 2 + 1
        depth_all = max(depth_all, max(d for _k, d, _p, _s in nodes))
        fig.add_trace(_edge_trace(_bst_segments(nodes)), row=row, col=col)
        fig.add_trace(go.Scatter(
            x=[k for k, _d, _p, _s in nodes], y=[-d for _k, d, _p, _s in nodes], mode="markers+text", text=[str(k + 1) for k, _d, _p, _s in nodes],
            textfont=dict(size=9, color="white"), marker=dict(size=[14 + 16 * math.sqrt(p[k] / pmax) for k, _d, _p, _s in nodes], color=C.COLOR_PRIMARY),
            hovertemplate=[f"Schlüssel {k + 1}: p = {p[k]:.4f}, besuchte Knoten {d}<extra></extra>" for k, d, _p, _s in nodes], showlegend=False), row=row, col=col)
    fig.update_layout(height=620, margin=dict(l=10, r=10, t=40, b=10), plot_bgcolor="rgba(0,0,0,0)", showlegend=False)
    fig.update_yaxes(range=[-depth_all - 0.6, 0.6])
    return _tree_axes(fig)


def build_entropy_chart(rows: list):
    """Optimum (Knoten), H (Bit) und Untergrenze max(1; H/log₂3) (Knoten) über den Zipf-Exponenten: drei Einheiten in einem Bild, darum je Spur beschriftet."""
    xs = [r["label"].replace("Zipf s = ", "s = ") for r in rows]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=xs, y=[r["opt"] for r in rows], mode="lines+markers", line=dict(color=C.COLOR_PRIMARY, width=3), name="Optimum (Knoten)"))
    fig.add_trace(go.Scatter(x=xs, y=[r["H"] for r in rows], mode="lines+markers", line=dict(color=C.COLOR_WARN, width=3, dash="dot"), name="Entropie H (Bit)"))
    fig.add_trace(go.Scatter(x=xs, y=[r["lb"] for r in rows], mode="lines+markers", line=dict(color="rgba(128,128,128,0.9)", dash="dash"),
                             name="Untergrenze max(1; H/log₂3) (Knoten)"))
    fig.update_xaxes(title_text="Zipf-Exponent")
    fig.update_yaxes(title_text="Knoten bzw. Bit (verschiedene Einheiten!)", rangemode="tozero")
    return _base(fig, height=340)


def build_dp_chart(steps: int, cubic: int, bound: int):
    """Kandidatenwurzeln: Knuth-DP (gemessen), Schranke Σ(2n − l), kubisches DP n(n+1)(n+2)/6 (gezählt); logarithmische Achse."""
    labels = ["Knuth-DP (gemessen)", "Schranke Σ(2n − l)", "kubisches DP (Formel)"]
    vals = [steps, bound, cubic]
    fig = go.Figure(go.Bar(x=labels, y=vals, marker_color=[C.COLOR_PRIMARY, "rgba(128,128,128,0.7)", C.COLOR_WARN], text=[f"{v:,}".replace(",", ".") for v in vals],
                           textposition="outside", hovertemplate="%{x}: %{y:,} Kandidatenwurzeln<extra></extra>"))
    fig.update_yaxes(title_text="Kandidatenwurzeln", type="log")
    return _base(fig, height=320, legend=False)
