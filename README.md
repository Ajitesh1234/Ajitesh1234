<div align="center">
  <a href="https://github.com/Ajitesh1234?tab=repositories"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/dark/banner.svg"><img src="assets/light/banner.svg" width="100%" alt="Ajitesh Mohapatra. Quantitative finance, applied ML, safety-critical systems. A chart of Predictor holdout returns by predicted decile."></picture></a>
</div>

## Selected work

<table>
  <tr>
    <td colspan="3" width="50%" valign="top">
      <a href="https://github.com/Ajitesh1234/Predictor"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/dark/predictor.svg"><img src="assets/light/predictor.svg" width="100%" alt="Predictor: live paper trading. A model ranks about 500 US stocks every 10 trading days."></picture></a>
    </td>
    <td colspan="3" width="50%" valign="top">
      <a href="https://github.com/Ajitesh1234/QuantRanker"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/dark/quantranker.svg"><img src="assets/light/quantranker.svg" width="100%" alt="QuantRanker: leakage-safe stock ranking with purged walk-forward validation."></picture></a>
    </td>
  </tr>
  <tr>
    <td colspan="2" width="33%" valign="top">
      <a href="https://regdrift.onrender.com"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/dark/regdrift.svg"><img src="assets/light/regdrift.svg" width="100%" alt="RegDrift: flags RPA bots that became non-compliant after an RBI circular. Live demo."></picture></a>
    </td>
    <td colspan="2" width="33%" valign="top">
      <a href="https://ringhunter.onrender.com"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/dark/ringhunter.svg"><img src="assets/light/ringhunter.svg" width="100%" alt="RingHunter: holds coordinated buyer rings at PayPal checkout. Live demo."></picture></a>
    </td>
    <td colspan="2" width="33%" valign="top">
      <a href="https://github.com/Ajitesh1234/yubi-challenge-p5"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/dark/aegis.svg"><img src="assets/light/aegis.svg" width="100%" alt="Aegis: agents manage client portfolios behind a compliance gate."></picture></a>
    </td>
  </tr>
  <tr>
    <td colspan="2" width="33%" valign="top">
      <a href="https://ajitesh1234.github.io/touchdown-qnx/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/dark/touchdown.svg"><img src="assets/light/touchdown.svg" width="100%" alt="Touchdown: fault-injection testbed on QNX 8.0. Demo site."></picture></a>
    </td>
    <td colspan="2" width="33%" valign="top">
      <a href="https://github.com/Ajitesh1234/Netdoctor"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/dark/netdoctor.svg"><img src="assets/light/netdoctor.svg" width="100%" alt="NetDoctor: finds why a website is slow or unreachable. Version 1.2.0."></picture></a>
    </td>
    <td colspan="2" width="33%" valign="top">
      <a href="https://github.com/Ajitesh1234/netguardian-mcp"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/dark/netguardian.svg"><img src="assets/light/netguardian.svg" width="100%" alt="NetGuardian: an MCP server that lets Alexa+ answer questions about home Wi-Fi."></picture></a>
    </td>
  </tr>
</table>

<sub>Each figure sketches the core idea of its project. Only the chart in the title block is real data (Predictor's holdout). Tiles link to the live demo where one exists, otherwise to the repository. Demos run on free tiers and can take about a minute to wake. Simulation and backtest numbers come from each project's own tests, not from real trading.</sub>

## How I work

- **Decide the test before the result.** QuantRanker declares its trials and pass rule in advance and reports every one, including those that fail.
- **Look for the flaw in my own work first.** Predictor's audit found hindsight bias in its backtest, so I corrected it and documented it.
- **Ship something others can run.** Most projects have CI, tests, a Docker image or a live demo.

## Stack

| | |
|---|---|
| Languages | Python, C, Kotlin |
| Machine learning and data | LightGBM, scikit-learn, pandas, NumPy |
| Agents and LLM tooling | LangGraph, ChromaDB, Model Context Protocol, Groq, Gemini |
| Backend and delivery | FastAPI, Starlette, PostgreSQL, Docker, GitHub Actions, Render |
| Real-time systems | QNX 8.0, QEMU, message passing |

## In progress

- **Predictor** keeps rebalancing its paper account every 10 trading days. New ideas are judged on forward data only, under rules written in advance.
- **QuantRanker** records a new ranking after each US market close, so its live results build up in the open.

## Contact

[ajitesh2004@gmail.com](mailto:ajitesh2004@gmail.com) &nbsp;·&nbsp; [All repositories](https://github.com/Ajitesh1234?tab=repositories)
