# Visual Evidence Gallery

## Purpose

The Streamlit dashboard includes a 12-image gallery so a reviewer can visually inspect the sample scenario alongside the indexed frame records. Each image filename maps to one stable sample frame ID: `assets/demo_frames/ag-demo-001.jpg` through `ag-demo-012.jpg`.

## Provenance and limitation

The images are synthetic illustrative CCTV-style stills generated for this prototype's presentation layer. They are not footage captured by a drone, a security camera, or a real property. The scene details are chosen to visually correspond with the sample text descriptions (blue pickup, delivery van, gate activity, dog, warehouse worker, red sedan and worker carrying a box).

The gallery assets are deliberately stored in `display_image_path`, a separate field from `image_path`. `display_image_path` is used only to display the illustrative gallery image. It is not passed to the vision-language model. The `image_path` field remains reserved for genuine image files supplied to the optional VLM analysis path.

## UI behavior

- The dashboard shows a three-column gallery with frame ID, zone, timestamp, description and parsed object labels.
- The frame index includes filters by description/object, zone and object type.
- A selected-frame preview displays the still corresponding to the chosen indexed record.
- A missing image file is handled with a visible placeholder message; frame indexing remains usable.

## Correct interpretation

These assets make the simulated demonstration easier to understand and give the reviewer a visual frame-navigation experience. They must not be described as live camera footage or used as evidence that the VLM has recognized objects. For actual visual-model evaluation, use a permitted real video clip, sample image frames with the supplied OpenCV script, configure a compatible VLM endpoint, and record the model-generated detections and provider metadata.
