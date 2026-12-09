import plotly.express as px
import plotly.graph_objects as go

NAMES = {"naive": "Naive A/B", "psm": "PSM", "ipw": "IPW",
         "Naive": "Naive A/B", "PSM": "PSM", "IPW": "IPW"}
COLORS = {"Naive A/B": "#EF4444", "PSM": "#4F46E5", "IPW": "#10B981"}


def estimates_bar(truth, estimates: dict):
    labels = [NAMES.get(k, k) for k in estimates]
    fig = go.Figure(go.Bar(
        x=labels, y=list(estimates.values()),
        marker_color=[COLORS.get(l, "#6B7280") for l in labels],
        text=[f"{v:.3f}" for v in estimates.values()], textposition="outside",
    ))
    fig.add_hline(y=truth, line_dash="dash", line_color="#111827",
                  annotation_text=f"True effect {truth:.3f}", annotation_position="top left")
    fig.update_layout(yaxis_title="Estimated lift", height=380, showlegend=False)
    return fig


def love_chart(before, after):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=before.abs(), y=list(before.index), mode="markers", name="Before matching",
                             marker=dict(color="#EF4444", size=11)))
    fig.add_trace(go.Scatter(x=after.abs(), y=list(after.index), mode="markers", name="After matching",
                             marker=dict(color="#4F46E5", size=11)))
    fig.add_vline(x=0.1, line_dash="dash", line_color="#6B7280", annotation_text="0.1 threshold")
    fig.update_layout(xaxis_title="Absolute standardized mean difference", height=380)
    return fig


def overlap_hist(df):
    fig = go.Figure()
    for flag, name, color in [(1, "Treated", "#4F46E5"), (0, "Control", "#F59E0B")]:
        fig.add_trace(go.Histogram(x=df.loc[df["treated"] == flag, "ps"], name=name,
                                   opacity=0.65, nbinsx=40, marker_color=color))
    fig.update_layout(barmode="overlay", xaxis_title="Propensity score", height=380)
    return fig


def synthetic_chart(actual, synthetic, launch_week):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=actual.index, y=actual.values, name="Treated region",
                             line=dict(color="#4F46E5", width=3)))
    fig.add_trace(go.Scatter(x=synthetic.index, y=synthetic.values, name="Synthetic control",
                             line=dict(color="#F59E0B", dash="dash", width=3)))
    fig.add_vline(x=launch_week, line_dash="dot", line_color="#6B7280", annotation_text="Launch")
    fig.update_layout(xaxis_title="Week", yaxis_title="Conversion rate", height=380)
    return fig


def placebo_hist(placebo, effect):
    fig = go.Figure(go.Histogram(x=placebo, name="Placebo effects", nbinsx=12, marker_color="#9CA3AF"))
    fig.add_vline(x=effect, line_color="#EF4444", line_width=3, annotation_text="Treated region")
    fig.update_layout(xaxis_title="Estimated effect", height=380, showlegend=False)
    return fig


def metric_lines(summary, column, title):
    data = summary.copy()
    data["method"] = data["method"].map(NAMES)
    fig = px.line(data, x="confounding", y=column, color="method", markers=True, title=title,
                  color_discrete_map=COLORS, category_orders={"method": ["Naive A/B", "PSM", "IPW"]})
    fig.update_traces(line=dict(width=3), marker=dict(size=9))
    fig.update_layout(height=400, legend_title_text="", xaxis_title="Confounding strength",
                      yaxis_title=column.upper() if column == "rmse" else "Bias")
    if column == "bias":
        fig.add_hline(y=0, line_color="#9CA3AF", line_width=1)
    return fig