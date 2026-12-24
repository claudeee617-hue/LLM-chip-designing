# chipforge design report

Idea: Design an INT8 matrix-multiply accelerator tile for LLM inference.
Crew mode: offline

## Spec
```json
{
  "name": "mat8-llm-tile",
  "array_n": 4,
  "data_width": 8,
  "acc_width": 32,
  "pipeline_stages": 2,
  "sram_kb": 64,
  "freq_mhz": 600,
  "process_node_nm": 7,
  "voltage": 0.75,
  "max_area_mm2": 12.0,
  "max_power_mw": 150.0,
  "min_accuracy": 0.99
}
```

## Verification
6/6 checks passed

## PPA proxy
- Area: 0.637 mm2 (budget 12.0)
- Power: 5.75 mW (budget 150.0)
- Peak: 19.2 GOPS
- Effective: 12.8 GOPS
- Utilization: 0.667
- Score: 2227.5 GOPS/W effective
- Feasible: True

## Next steps
- Design is feasible. Run the autoresearch loop to climb GOPS/W.
