import plotly.express as px
import plotly.graph_objects as go


def estimates_bar(truth, estimates: dict):
    fig = go.Figure(go.Bar(x=list(estimates), y=list(estimates.values())))
    fig.add_hline(y=truth, line_dash="dash", line_color="red", annotation_text="True effect")
    fig.update_layout(yaxis_title="Estimated lift", height=380)
    return fig


def love_chart(before, after):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=before.abs(), y=list(before.index), mode="markers", name="Before matching"))
    fig.add_trace(go.Scatter(x=after.abs(), y=list(after.index), mode="markers", name="After matching"))
    fig.add_vline(x=0.1, line_dash="dash", line_color="gray")
    fig.update_layout(xaxis_title="Absolute standardized mean difference", height=380)
    return fig


def overlap_hist(df):
    fig = go.Figure()
    for flag, name in [(1, "Treated"), (0, "Control")]:
        fig.add_trace(go.Histogram(x=df.loc[df["treated"] == flag, "ps"], name=name, opacity=0.6, nbinsx=40))
    fig.update_layout(barmode="overlay", xaxis_title="Propensity score", height=380)
    return fig


def synthetic_chart(actual, synthetic, launch_week):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=actual.index, y=actual.values, name="Treated region"))
    fig.add_trace(go.Scatter(x=synthetic.index, y=synthetic.values, name="Synthetic control", line=dict(dash="dash")))
    fig.add_vline(x=launch_week, line_dash="dot", line_color="gray")
    fig.update_layout(xaxis_title="Week", yaxis_title="Conversion rate", height=380)
    return fig


def placebo_hist(placebo, effect):
    fig = go.Figure(go.Histogram(x=placebo, name="Placebo effects", nbinsx=12))
    fig.add_vline(x=effect, line_color="red", annotation_text="Treated region")
    fig.update_layout(xaxis_title="Estimated effect", height=380)
    return fig


def metric_lines(summary, column, title):
    fig = px.line(summary, x="confounding", y=column, color="method", markers=True, title=title)
    fig.update_layout(height=400)
    return fig
