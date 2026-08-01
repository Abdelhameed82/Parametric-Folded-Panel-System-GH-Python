## Overview

This project demonstrates a procedural workflow for creating folded panel geometries from a simple rectangular surface. The script evaluates opposite surface edges, generates movable control points, creates alternating fold segments, and constructs two complementary folded panel variations.


---


## Workflow

```
Create Base Surface
        │
        ▼
Evaluate Edges
        │
        ▼
Move Points in Y
        │
        ▼
Move Points Along Fold Vectors
        │
        ▼
Create Fold Lines
        │
        ▼
Build Folded Panels
```

---

## Parameters

| Parameter | Description |
|-----------|-------------|
| `width` | Width of the base surface |
| `height` | Height of the base surface |
| `origin` | Base point of the surface |
| `t_eval` | Evaluation parameter along opposite edges (0–1) |
| `y_dir` | Y-direction offset values |
| `switch` | Reverse fold direction |
| `amplitude` | Fold height along the fold vectors |
| `offset` | Display offset for the second panel |

---
