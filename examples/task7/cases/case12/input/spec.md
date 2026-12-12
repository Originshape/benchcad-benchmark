# shaft with spur gear

A 2 sections spur gear shaft consists of a spur gear mounted on a 2 section shaft.

The shaft is constructed in 2 sections from bottom to top: The 1st section is a smooth cylindrical shaft defined by shaft_diameter and shaft_length.

The spur gear is mounted on the 2nd section of shaft along the axial direction. The spur gear is characterized by parameters such as gear_number_tooth, gear_module, gear_height, and pressure_angle. The gear teeth are created using an involute profile, repeated in a circular pattern to achieve the specified gear_number_tooth. The gear_height defines the axial thickness of the gear.

## Key parameters

- **Shaft (section_1: smooth shaft)**
  - shaft_diameter = 16 mm
  - shaft_length = 30 mm

- **Spur gear (section_2)**
  - gear_number_tooth = 20
  - gear_module = 1 mm
  - gear_height = 20 mm
  - pressure_angle = 20 degree
  - gear_pitch_diameter = gear_number_tooth * gear_module = 20 * 1 mm = 20 mm
