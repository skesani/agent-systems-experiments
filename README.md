# Five experiments in agent systems
Sasikanth Kesani · [Companion articles](https://publications.sasikesani.com/articles/)

Run **make reproduce** in this directory with CPython 3.13, make, pip and access to PyPI. Tested on macOS arm64 with Python 3.13.11 and Wasmtime 51.0.0. The target creates a local environment, runs the five CPU experiments, writes results/metrics.json and five SVG figures, and runs smoke checks. Timing results vary. The original figures are preserved in git. No API keys, models or GPU required.

## Reading the arrays in metrics.json
* memory — two-hop accuracy (%), stale reads (%), number of refreshes. Three synthetic fact types and a deterministic planning agent. A sliding change log is supplied independently of the cache.
* lora — cold loads, evictions, p99 response ms, maximum response ms. Only arrival times come from trace data. Adapter choice, worker placement, and all costs are synthetic. Reservations update immediately. Directory is a centralized policy model, not a consensus implementation.
* carbon — modes give calls, proposals, accepted draft tokens, modeled milliseconds and modeled joules per 1,000 outputs. Curve pairs give modeled ms/output and micrograms CO2/output. Greedy character models. No electrical measurements. Offline grid ordering uses hindsight.
* graph — synchronous repair rounds, DAG checks, register count, deleted register count, visible edges, packed payload bytes. Keys denote vertex count. Uses Python 3.13 random sequences. No wall clock or network simulation.
* checkpoint — median and p95 restore microseconds, median elapsed microseconds including writes and capture, saved payload KiB. Suffix is pages touched per step. Controlled store offsets only. No external I/O, transparent fault handling or descriptor rollback.

## Data provenance
data/arrivals.txt derives from the [Azure conversation trace](https://github.com/Azure/AzurePublicDataset/blob/master/data/AzureLLMInferenceTrace_conv.csv) by Microsoft, sorted TIMESTAMP values truncated to microseconds and rounded to ms relative to the earliest arrival. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cite Patel et al., Splitwise, ISCA 2024. No user prompts are included.

data/grid.txt is the actual national intensity column from the [National Energy System Operator Carbon Intensity API](https://api.carbonintensity.org.uk/intensity/2025-01-10T00:00Z/2025-01-11T00:30Z), restricted to half hours starting 10 January 2025 UTC in Great Britain, in g CO2/kWh. Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). These are average intensities, not marginal emissions.

The final article diagrams and charts use the -system and -chart suffixes. sensitivity.py runs the threshold, eviction, grid ordering, graph seed and repeated-write controls. The reference measurements in this repository were recorded before rerunning the timing harness. Read results/controls.txt for control outcomes.
