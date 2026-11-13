within Habitat;
model SolarArray "Twelve-module fixed site PV array"
  parameter Real area_m2 = 23.8;
  parameter Real module_efficiency = 0.22;
  parameter Real temperature_factor = 0.90;
  parameter Real normal_x = 0.0;
  parameter Real normal_y = 0.988;
  parameter Real normal_z = 0.156;
  input Real direct_irradiance_w_m2 = 1361.0;
  input Real atmospheric_transmission = 0.72;
  input Real sun_visibility = 1.0;
  input Real sun_mount_x = 0.0;
  input Real sun_mount_y = 1.0;
  input Real sun_mount_z = 0.0;
  output Real surface_irradiance_w_m2;
  output Real incidence_cosine;
  output Real available_power_w;
protected
  Real sun_direction_norm;
  Real array_alignment;
equation
  assert(area_m2 > 0.0 and module_efficiency >= 0.0 and module_efficiency <= 1.0
    and temperature_factor >= 0.0 and atmospheric_transmission >= 0.0
    and atmospheric_transmission <= 1.0 and sun_visibility >= 0.0
    and sun_visibility <= 1.0,
    "PV array requires positive area and bounded efficiencies, visibility and transmission");
  assert(direct_irradiance_w_m2 >= 0.0,
    "PV irradiance cannot be negative");
  surface_irradiance_w_m2 = direct_irradiance_w_m2 * atmospheric_transmission;
  sun_direction_norm = sqrt(max(1.0e-12,
    sun_mount_x^2 + sun_mount_y^2 + sun_mount_z^2));
  array_alignment = (sun_mount_x * normal_x + sun_mount_y * normal_y
    + sun_mount_z * normal_z) / sun_direction_norm;
  incidence_cosine = min(1.0, max(0.0, array_alignment));
  available_power_w = area_m2 * module_efficiency * temperature_factor
    * surface_irradiance_w_m2 * sun_visibility * incidence_cosine;
end SolarArray;
