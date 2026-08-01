

import Grasshopper as ghc
import ghpythonlib.components as gh

WEAVE_PATTERN = (0, 1, 1, 0)


# ============================================================
# 1. CREATE BASE SURFACE
# ============================================================

def create_base_surface(width, height, origin):
    """
    Create a rectangular planar surface on the XZ plane.

    Parameters
    ----------
    width : float
        Surface width.
    height : float
        Surface height.
    origin : Point3d
        Base point of the surface.

    """
    return gh.PlaneSurface(gh.XZPlane(origin), width, height)


# ============================================================
# 2. EVALUATE ONLY OPPOSITE EDGES
# ============================================================

def evaluate_surface_edges(surface, t_eval):
    """
    Evaluate the two opposite edges of the surface.
    """
    edges = gh.DeconstructBrep(surface)[1]
    center = gh.Area(surface)[1]
    
    evaluation_points = []
    fold_vectors = []
    boundary_edges = []

    for i, crv in enumerate(edges):

        # Evaluate every other edge (opposite edges).
        if i % 2 == 0:

            reparam_curve = gh.Pufferfish.ReparameterizeCurve(crv)[0]

            evaluation_points.append(
                gh.EvaluateCurve(reparam_curve, t_eval)[0]
            )

            fold_vectors.append(
                gh.Vector2Pt(
                    gh.CurveMiddle(crv),
                    center,
                    False
                )[0]
            )

        else:
            boundary_edges.append(crv)

    return evaluation_points, fold_vectors, boundary_edges


# ============================================================
# 3. MOVE POINTS IN Y DIRECTION
# ============================================================

def move_points_y(evaluation_points, y_dir, switch):
    """
    Move evaluation points along the Y-axis.
    """
    if not switch:
        y_dir = gh.ReverseList(y_dir)

    return [
        gh.Move(pt, gh.UnitY(-distance))[0]
        for pt, distance in zip(evaluation_points, y_dir)
    ]


# ============================================================
# 4. MOVE POINTS ALONG FOLD VECTORS
# ============================================================

def move_points_vector(y_points, fold_vectors, amplitude):
    """
    Move points along the fold vectors to control fold depth.
    """
    move_vectors = gh.Amplitude(fold_vectors, amplitude)

    return [
        gh.Move(pt, vector)[0]
        for pt, vector in zip(y_points, move_vectors)
    ]


# ============================================================
# 5. CREATE FOLD LINES
# ============================================================

def create_fold_lines(y_points, fold_points):
    """
    Weave two point sets together and generate fold line segments.
    """
    woven_points = gh.Weave(
        WEAVE_PATTERN,
        y_points,
        fold_points
    )

    fold_lines = [
        gh.Line(pt1, pt2)
        for pt1, pt2 in zip(woven_points, woven_points[1:])
    ]

    reverse_fold_lines = gh.FlipCurve(
        gh.ReverseList(fold_lines)
    )[0]

    return fold_lines, reverse_fold_lines


# ============================================================
# 6. BUILD FOLDED PANELS
# ============================================================

def create_panel(crv, fold_segments):
    """
    Construct a folded panel from a boundary edge and fold segments.
    """
    start_pt = gh.EndPoints(crv)[0]

    extruded_panel = gh.ExtrudePoint(
        fold_segments[:-1],
        start_pt
    )

    ruled_panel = gh.RuledSurface(
        crv,
        fold_segments[-1]
    )

    return gh.Merge(extruded_panel, ruled_panel)


def create_panels(boundary_edges,
                  fold_lines,
                  reverse_fold_lines,
                  t_eval):
    """
    Build the two folded panels.
    """
    segment_sets = (fold_lines, reverse_fold_lines)

    if t_eval >= 0.5:
        boundary_edges = gh.FlipCurve(boundary_edges)[0]
        segment_sets = (reverse_fold_lines, fold_lines)

    return tuple(
        create_panel(edge, segments)
        for edge, segments in zip(boundary_edges, segment_sets)
    )


# ============================================================
# EXECUTE WORKFLOW
# ============================================================

surface = create_base_surface(
    width,
    height,
    origin
)

evaluation_points, fold_vectors, boundary_edges = (
    evaluate_surface_edges(
        surface,
        t_eval
    )
)

y_points = move_points_y(
    evaluation_points,
    y_dir,
    switch
)

fold_points = move_points_vector(
    y_points,
    fold_vectors,
    amplitude
)

fold_lines, reverse_fold_lines = create_fold_lines(
    y_points,
    fold_points
)

panel1, panel2 = create_panels(
    boundary_edges,
    fold_lines,
    reverse_fold_lines,
    t_eval
)

panel2 = gh.Move(
    panel2,
    gh.UnitY(-offset)
)[0]
