# Makers District: reconstruction plan

Each step ends with a check. Statuses follow the platform rules; nothing becomes `confirmed` without an official source.

## Step 1: Scale and orientation (blocked on inputs)

1. **Scale:** model scale (e.g. 1:500 on the table label) × one physical model dimension measured in the SfM cloud, or one real dimension from a masterplan. Facts derived from it become `measured`, with `tolerance_m` from the residuals.
2. **Orientation:**
   - North arrow from the masterplan, or the Makers District outline aligned to a satellite or OSM footprint of the reclaimed land. The second needs your OK to use public map data.
   - Record the result in `project.json.geo`.
3. **Check:**
   - Model a second known distance and compare it to the source; the error goes into `tolerance_m`.
   - Overlay the plan view on the masterplan and check visually.

## Step 2: Site layout from the cloud

1. **Trace the elements:** coastline, the table/land boundary, road centrelines, parks and pools on the plan view, all in SfM units for now, through a small trace tool (it outputs polygons into `site.json`).
2. **Building footprints:** fit to wall points (the orange/green outlines in `renders/sfm_plan_height.png`).
   - Footprint position and orientation: `measured` once scaled.
   - Shape: `estimated` for curved or twisted towers. The SfM cloud is sparse on glass.
3. **Heights:** read the roof points per tower, cross-checking against frames where the roof is visible.
   - `measured` with tolerance if the roof is clearly reconstructed.
   - `estimated` otherwise. A floor count from the model or brochure × an assumed storey height stays `estimated`.
4. **Check:**
   - Reproject the footprints into 6–8 frames and overlay them; misfit over 2 % of the building width means a fix.
   - `studio check makers-district` passes.

## Step 3: Massing build (`studio run makers-district build`)

- **Towers:** plain masses with their podiums. No facade, balcony or window detail unless a facade spec is justified by references; the model shows rhythm, but not at a measurable resolution.
- **Twisted towers:** need a new builder primitive, a footprint with per-floor rotation and offset. Its rotation per floor is `estimated` from frames.
- **Landscape:**
  - Roads, parks, pools, beach and breakwaters come from the traced polygons.
  - Trees stay `symbolic`; their positions can come from the model photos where visible.
- **Checks:** the blender-asset-qa gate and the export validator (as today).

## Step 4: Viewer and cinematic

These are platform work (`docs/studio/ROADMAP.md`); the rest of this plan is specific to Makers District:
- fly mode, mobile touch controls, building labels and info panels from `site.json`, massing and masterplan modes, and camera bookmarks;
- a masterplan-explainer cinematic: hold the plan view, zoom into a building, show a supporting photo or shot, then return.

## Step 5: Visual enhancement (GPU later)

- **Materials:** taken from model photos and brochure renders. Their status is `conceptual` where they come from renders.
- **Photoreal stills and cinematics:**
  - Blender Cycles on a GPU machine, or Unreal when available.
  - Higgsfield for AI cinematic shots generated from our own renders as start/end frames. Kept in `videos/ai/`, labelled `conceptual`, and never fed back into geometry.

## Not planned without your decision

- **Interiors:** the brochure's Sunstone floor plans are explicitly schematic and not to scale. They could drive a **conceptual, labelled** interior later, only if you approve.
- **Unbuilt or context areas:** the north-end ring basin and anything outside Makers District, until the masterplan says what belongs to the development.
