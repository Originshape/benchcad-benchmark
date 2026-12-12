# spur gear

A spur gear consists of a toothed gear body, a central hub, and a round bore through the center.

The toothed gear body is defined by number_of_teeth, gear_module, pressure_angle, pitch_diameter, outer_diameter, root_diameter, face_width, addendum, dedendum, whole_depth, circular_pitch, base_diameter, and tooth_thickness.

The central hub is integrated with the gear body and is characterized by hub_diameter, hub_width, and overall_width.

The round bore is centered on the gear axis and is defined by shaft_diameter.

## Key parameters

- pressure_angle = 20 degrees
- gear_module = 1 mm
- number_of_teeth = 45
- pitch_diameter = 45 mm
- outer_diameter = 47 mm
- face_width = 6 mm
- hub_diameter = 16 mm
- hub_width = 6 mm
- shaft_diameter = 8 mm
- overall_width = 12 mm
- addendum = gear_module = 1 = 1 mm  # ISO 21771 / standard spur gear geometry
- dedendum = 1.25 * gear_module = 1.25 * 1 = 1.25 mm  # ISO 21771 / standard spur gear geometry
- root_diameter = pitch_diameter - 2 * dedendum = 45 - 2 * 1.25 = 42.5 mm  # ISO 21771 / standard spur gear geometry
- circular_pitch = pi * gear_module = pi * 1 = 3.142 mm  # ISO 21771 / standard spur gear geometry
- base_diameter = pitch_diameter * cos(pressure_angle) = 45 * cos(20) = 42.286 mm  # ISO 21771 / standard spur gear geometry
- whole_depth = addendum + dedendum = 1 + 1.25 = 2.25 mm  # ISO 21771 / standard spur gear geometry
- tooth_thickness = circular_pitch / 2 = 3.142 / 2 = 1.571 mm  # ISO 21771 / standard spur gear geometry
