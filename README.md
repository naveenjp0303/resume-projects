# Project Lab · Naveen JP

A browser portfolio for seven résumé projects spanning embedded systems, robotics, energy analytics, and applied AI. This repository contains six independent portfolio reconstructions and links to the existing AURA Glove team demo.

**Provenance:** The original source for the six reconstructed projects was not recovered. The reconstructions demonstrate the concepts described in the résumé; they are not the original hardware, datasets, models, deployments, or validation results. Sensor, energy, and seismic measurements shown in the reconstructions are synthetic. AURA Glove is a separate, existing REVA University team project.

## Run locally

No application dependencies or API credentials are required for the browser demos. From this directory, serve the files with Python:

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

On Windows where the Python launcher is available, use `py -m http.server 8000 --bind 127.0.0.1`. Then open <http://127.0.0.1:8000/>. Each reconstruction has a direct HTML entry point, so the project index and demos can also be hosted as static files without a build command.

## Project index

| Project | Entry point | What it demonstrates |
| --- | --- | --- |
| AURA-M · AURA Glove | [Existing team demo](https://auraglove.hatchable.site/) · [Source repository](https://github.com/naveenjp0303/aura-glove) | Browser-based 3D glove, hand tracking, and motion replay. Not a reconstruction in this repo. |
| AI-Based Transformer Health Monitoring | [transformer-health.html](transformer-health.html) | Simulated transformer telemetry and alerts. |
| Predictive Maintenance of Induction Motors | [motor-maintenance.html](motor-maintenance.html) | Sensor features and simulated fault prediction. |
| Industrial Energy Analytics Dashboard | [energy-analytics.html](energy-analytics.html) | Consumption and demand analysis from synthetic industrial energy readings. |
| IoT-Based Smart Energy and Irrigation System | [smart-irrigation.html](smart-irrigation.html) | Sensor-driven irrigation behavior and water/pump-energy tracking. |
| Earthquake Stabilized Dialysis System | [seismic-simulation.html](seismic-simulation.html) | Educational vibration-response comparison for an inert payload; no clinical or hardware use. |
| Justice Bot: AI Legal Assistant | [justice-bot.html](justice-bot.html) | General topic routing to official Indian legal resources; not personalized advice. |

The browser simulations are educational. Do not use them to make decisions about industrial equipment, medical devices, or legal matters.
