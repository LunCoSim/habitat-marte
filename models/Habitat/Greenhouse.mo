within Habitat;
model Greenhouse "Light-limited hydroponic crop and gas exchange"
  parameter Real cabin_volume_m3 = 120.0;
  parameter Real carbon_dioxide_gas_constant_j_kg_k = 188.9;
  parameter Real cabin_temperature_k = 295.15;
  parameter Real pressure_mmhg_to_pa = 133.322;
  parameter Real light_transmission = 0.65;
  parameter Real carbon_dioxide_capacity_kg_day = 0.45;
  parameter Real crop_water_capacity_kg_day = 3.0;
  parameter Real biomass_capacity_kg = 36.0;
  parameter Real fresh_yield_capacity_kg_day = 0.65;
  parameter Real biomass_growth_capacity_kg_day = 0.80;
  input Real surface_irradiance_w_m2 = 700.0;
  input Real sun_visibility = 1.0;
  input Real cabin_pco2_mmhg = 2.0;
  input Real power_service_fraction = 1.0;
  output Real light_fraction;
  output Real carbon_dioxide_uptake_kg_s;
  output Real oxygen_generation_kg_s;
  output Real water_use_kg_s;
  output Real fresh_produce_kg_day;
  output Real crop_biomass_kg(start=20.0, fixed=true, min=0.0);
protected
  Real available_co2_kg;
  Real crop_growth_kg_s;
  Real crop_harvest_kg_s;
equation
  assert(cabin_volume_m3 > 0.0 and biomass_capacity_kg > 0.0
    and light_transmission >= 0.0 and light_transmission <= 1.0,
    "Greenhouse requires positive volume and biomass capacity and bounded transmission");
  assert(surface_irradiance_w_m2 >= 0.0 and sun_visibility >= 0.0
    and sun_visibility <= 1.0 and power_service_fraction >= 0.0
    and power_service_fraction <= 1.0,
    "Greenhouse light and service inputs are outside their physical bounds");
  light_fraction = min(1.0, max(0.0,
    surface_irradiance_w_m2 * sun_visibility * light_transmission / 500.0));
  available_co2_kg = max(0.0, cabin_pco2_mmhg * pressure_mmhg_to_pa
    * cabin_volume_m3 / (carbon_dioxide_gas_constant_j_kg_k * cabin_temperature_k));
  carbon_dioxide_uptake_kg_s = power_service_fraction
    * min(carbon_dioxide_capacity_kg_day / 86400.0 * light_fraction,
      available_co2_kg * 1.0e-5);
  oxygen_generation_kg_s = carbon_dioxide_uptake_kg_s * 32.0 / 44.0;
  water_use_kg_s = power_service_fraction * crop_water_capacity_kg_day
    / 86400.0 * light_fraction;
  crop_growth_kg_s = biomass_growth_capacity_kg_day / 86400.0 * light_fraction
    * max(0.0, 1.0 - crop_biomass_kg / biomass_capacity_kg);
  crop_harvest_kg_s = min(fresh_yield_capacity_kg_day / 86400.0 * light_fraction,
    max(0.0, (crop_biomass_kg - 5.0) * 0.03 / 86400.0));
  der(crop_biomass_kg) = crop_growth_kg_s - crop_harvest_kg_s;
  fresh_produce_kg_day = crop_harvest_kg_s * 86400.0;
end Greenhouse;
