# ui_gradio.py
import os
import pandas as pd
import plotly.express as px
import gradio as gr
from classifier import DocumentClassifier

# ---------------------- Model bootstrap ----------------------
def get_classifier():
    clf = DocumentClassifier()
    model_dir = "models"
    if not os.path.exists(os.path.join(model_dir, "vectorizer.pkl")):
        # First run: train and persist
        texts, labels = clf.load_data()
        X, y = clf.prepare_features(texts, labels)
        clf.train_models(X, y)
        clf.save_model()
    else:
        clf.load_model()
    return clf

clf = get_classifier()

# ---------------------- Inference helpers ----------------------
def _prob_table(prob_dict):
    # Return sorted table with percentages
    rows = sorted(prob_dict.items(), key=lambda kv: kv[1], reverse=True)
    df = pd.DataFrame(rows, columns=["Category", "Probability"])
    df["Probability"] = (df["Probability"] * 100).round(2)  # percent
    return df

def _prob_plot(df):
    # Horizontal bar chart with percent labels
    fig = px.bar(
        df,
        x="Probability",
        y="Category",
        orientation="h",
        text="Probability",
        range_x=[0, 100],
    )
    fig.update_traces(
        texttemplate="%{text:.1f}%",
        textposition="outside",
        hovertemplate="%{y}: %{x:.2f}%<extra></extra>",
    )
    fig.update_layout(
        margin=dict(l=60, r=30, t=10, b=10),
        xaxis_title="Probability (%)",
        yaxis_title="",
        yaxis=dict(categoryorder="total ascending"),
        height=280,
    )
    return fig

def classify(text, model_name):
    if not text or not text.strip():
        return (
            "No text provided.",
            pd.DataFrame(columns=["Category", "Probability"]),
            px.scatter()  # empty plot
        )
    result = clf.predict(text, model_name=model_name)
    table = _prob_table(result["probabilities"])
    fig = _prob_plot(table)
    label = f"Predicted: {result['prediction'].title()}  •  Model: {result['model_used'].replace('_',' ').title()}"
    return label, table, fig

def maybe_classify(text, model_name, auto):
    # When auto-classify is off, do not change outputs on text change
    if not auto:
        return gr.update(), gr.update(), gr.update()
    return classify(text, model_name)

# ---------------------- UI ----------------------
theme = gr.themes.Soft(
    primary_hue="blue",
    neutral_hue="slate",
)

CUSTOM_CSS = """
#title {
  background: #1f1f1f;
  color: #ffffff;
  padding: 12px 18px;
  border-radius: 8px;
  display: inline-block;
}
#subtitle {
  color: #cbd5e1;
  margin-top: 6px;
}
#panel {
  background: #0f0f0f;
  border: 1px solid #2a2a2a;
  border-radius: 10px;
  padding: 16px;
}
#runbtn > button {
  height: 56px;
  font-size: 18px;
  font-weight: 600;
}
"""

with gr.Blocks(theme=theme, css=CUSTOM_CSS, title="Document Classification System") as demo:
    gr.Markdown("<div id='title'><strong>Document Classification System</strong></div>")
    gr.Markdown("<div id='subtitle'>Categories: Politics | Business | Health</div>")

    with gr.Row():
        with gr.Column(scale=3, elem_id="panel"):
            txt = gr.Textbox(
                label="Input text",
                placeholder="Paste text here...",
                lines=12,
            )
            with gr.Row():
                model = gr.Radio(
                    ["naive_bayes", "logistic_regression"],
                    value="naive_bayes",
                    label="Model",
                    show_label=True,
                )
                auto = gr.Checkbox(
                    value=True,
                    label="Auto-classify while typing",
                )
            runbtn = gr.Button("Classify", variant="primary", elem_id="runbtn")
        with gr.Column(scale=2, elem_id="panel"):
            result_label = gr.Textbox(
                label="Result",
                value="",
                interactive=False,
                show_label=True,
            )
            table = gr.Dataframe(
                headers=["Category", "Probability"],
                datatype=["str", "number"],
                col_count=(2, "fixed"),
                row_count=(3, "fixed"),
                label="Confidence (descending)",
                interactive=False,
            )
            chart = gr.Plot(label="Confidence chart")

    # Interactions
    runbtn.click(classify, inputs=[txt, model], outputs=[result_label, table, chart])
    txt.change(maybe_classify, inputs=[txt, model, auto], outputs=[result_label, table, chart])
    model.change(maybe_classify, inputs=[txt, model, auto], outputs=[result_label, table, chart])
    auto.change(maybe_classify, inputs=[txt, model, auto], outputs=[result_label, table, chart])

if __name__ == "__main__":
    demo.launch()
