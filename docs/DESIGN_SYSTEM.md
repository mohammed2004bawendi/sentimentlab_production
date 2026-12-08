# SentimentLab Research Edition

The interface uses a light slate canvas, white panels, and an indigo accent. Negative, neutral, and positive results use rose, amber, and teal with their Turkish labels shown alongside the colors. The design uses 12 px card corners, restrained shadows, and a local Inter or Segoe UI font stack. Outline icons are delivered as inline SVG masks with no icon or font downloads.

| Area | Treatment |
|---|---|
| Navigation | Compact wordmark, six native buttons, SVG icons, an active treatment and artifact availability. Streamlit supplies the collapsible sidebar. |
| Overview | Four icon KPIs, a zero-based historical comparison, best-model spotlight, a neutral-class finding, and links into live work. |
| Analysis | Model cards, example buttons, character and token counts, and adjacent editor and result panels when width allows. The result shows three labeled probability bars and expandable load details. |
| Comparison | Toggleable model cards, select-all and clear controls, agreement, returned prediction cards, numeric sorting, and a linear or logarithmic latency chart. |
| Performance | Full-precision source data, TAPT deltas, historical class scores, annotated confusion matrices, and training curves. |
| Architectures and methodology | Architecture card selection, layer flows, verified hyperparameters, data distribution charts, split counts, and TAPT provenance. |

`sentimentlab/design.py` owns CSS tokens, interaction styles, and icons. `components.py` contains cards, panels, headings, flow diagrams, model selection, and probability presentation. `charts.py` shares the design palette and keeps the verified data values. Both active model selections and navigation use native Streamlit controls. Scrollable wide tables retain their columns on smaller devices.

Run the application as described in [README.md](../README.md). Run `python -m tests.verify_app` from `deployment_app` to exercise the six updated pages. The optional `python -m tests.verify_responsive` runner uses Playwright and the local server. Set `SENTIMENTLAB_TEST_CHROMIUM` to use a compatible installed Chromium executable. Playwright is a test-only dependency.

Phase 03 browser coverage includes desktop Chrome at 1440, 1024, and 390 CSS pixels. The checks cover each page heading, main-page overflow, visible keyboard focus, Enter activation, real sentiment and comparison results, chart rendering, and the editor and result layout at the largest and smallest widths. Original screenshots remain in the development workspace. The optional browser runner writes new captures to the ignored .test-artifacts directory. The checked text pairs for core navigation, actions, and semantic results measure at least 5.14:1 contrast.

Wide tables use Streamlit's contained horizontal scrolling on narrow screens. The redesign uses a single light theme.
