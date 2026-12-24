# chipforge research report

Iterations: 60 | seed: 0
Baseline score: 2227.5 GOPS/W
Best score: 4803.7 GOPS/W
Kept improvements: 3

## Best spec
```json
{
  "name": "mat8-llm-tile",
  "array_n": 4,
  "data_width": 8,
  "acc_width": 16,
  "pipeline_stages": 4,
  "sram_kb": 64,
  "freq_mhz": 1200,
  "process_node_nm": 7,
  "voltage": 0.75,
  "max_area_mm2": 12.0,
  "max_power_mw": 150.0,
  "min_accuracy": 0.99
}
```

## Improvements kept
- iter 3: 2672.99 GOPS/W  (N=4, acc=32, pipe=4, sram=64 KB, freq=600 MHz)
- iter 9: 4800.61 GOPS/W  (N=4, acc=32, pipe=4, sram=64 KB, freq=1200 MHz)
- iter 16: 4803.69 GOPS/W  (N=4, acc=16, pipe=4, sram=64 KB, freq=1200 MHz)
