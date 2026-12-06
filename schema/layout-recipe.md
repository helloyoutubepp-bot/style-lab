# Layout recipe card

Use common fields, with `type: layout`, then add:

```yaml
canvas: {aspect: "16:9", width: 1920, height: 1080}
grid: ""
safe_areas: {}
zones:
  - {name: "", box: {x1: 0, y1: 0, x2: 100, y2: 100}, purpose: ""}
hierarchy: []
eye_path: ""
depth_layers: []
negative_space: ""
responsive_notes: []
wireframe_svg: ""
```

Coordinates use a top-left origin and normalized 0–100 values. Include safe-area and adaptation guidance; never assume a layout transfers unchanged between aspect ratios.
