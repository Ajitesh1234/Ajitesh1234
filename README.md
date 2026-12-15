<div align="center">
  <img src="assets/banner.svg" alt="Ajitesh Mohapatra: quantitative finance, applied ML, safety-critical systems" width="100%">
</div>

<br>

I build quantitative finance and machine learning systems, then test them hard enough to find out whether they work. My projects use purged validation, untouched holdouts and realistic costs, and each README states what the results do and do not show.

## Selected work

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="https://github.com/Ajitesh1234/Predictor"><img src="assets/cards/predictor.svg" width="100%" alt="Predictor: live paper trading. LightGBM ranks about 500 US stocks every 10 trading days."></a>
    </td>
    <td width="50%" valign="top">
      <a href="https://github.com/Ajitesh1234/QuantRanker"><img src="assets/cards/quantranker.svg" width="100%" alt="QuantRanker: leakage-safe stock ranking with purged walk-forward validation."></a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://regdrift.onrender.com"><img src="assets/cards/regdrift.svg" width="100%" alt="RegDrift: flags RPA bots that became non-compliant after an RBI circular. Live demo."></a>
    </td>
    <td width="50%" valign="top">
      <a href="https://ringhunter.onrender.com"><img src="assets/cards/ringhunter.svg" width="100%" alt="RingHunter: holds coordinated buyer rings at PayPal checkout. Live demo."></a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://ajitesh1234.github.io/touchdown-qnx/"><img src="assets/cards/touchdown.svg" width="100%" alt="Touchdown: fault-injection testbed on QNX 8.0."></a>
    </td>
    <td width="50%" valign="top">
      <a href="https://github.com/Ajitesh1234/yubi-challenge-p5"><img src="assets/cards/aegis.svg" width="100%" alt="Aegis: multi-agent portfolio management with a compliance gate."></a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://github.com/Ajitesh1234/Netdoctor"><img src="assets/cards/netdoctor.svg" width="100%" alt="NetDoctor: finds why a website is slow or unreachable. Version 1.2.0."></a>
    </td>
    <td width="50%" valign="top">
      <a href="https://github.com/Ajitesh1234/netguardian-mcp"><img src="assets/cards/netguardian.svg" width="100%" alt="NetGuardian: an MCP server that lets Alexa+ diagnose home networks."></a>
    </td>
  </tr>
</table>

<sub>Each card links to the live demo where there is one, otherwise to the repository. The demos run on free tiers and can take about a minute to wake. Simulation and backtest figures come from each project's own tests, not from real trading.</sub>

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
