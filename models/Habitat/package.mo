within ;
package Habitat
  // Conceptual 4-person analog habitat systems model. Reference values and study
  // assumptions are documented in the Twin's systems basis and references file.
  model LifeSupport
    parameter Integer crew = 4;
    parameter Real cabin_volume_m3 = 120.0;
    parameter Real cabin_temperature_setpoint_k = 295.15;
    parameter Real oxygen_specific_gas_constant_j_kg_k = 259.8;
    parameter Real carbon_dioxide_specific_gas_constant_j_kg_k = 188.9;
    parameter Real water_vapour_specific_gas_constant_j_kg_k = 461.5;
    parameter Real reference_pressure_mmhg_to_pa = 133.322;
    parameter Real oxygen_use_kg_person_day = 0.84;
    parameter Real carbon_dioxide_generation_kg_person_day = 1.00;
    parameter Real dry_food_solids_kg_person_day = 0.62;
    parameter Real water_use_kg_person_day = 5.0;
    parameter Real crew_water_vapour_kg_person_day = 1.2;
    parameter Real greywater_recovery_fraction = 0.85;
    parameter Real condensate_recovery_fraction = 0.90;
    parameter Real sabatier_water_per_co2 = 0.818;
    parameter Real electrolyzer_water_per_o2 = 1.125;
    parameter Real electrolysis_energy_kwh_per_kg_o2 = 5.3;
    parameter Real oxygen_setpoint_mmhg = 150.0;
    parameter Real carbon_dioxide_limit_mmhg = 3.0;
    parameter Real carbon_dioxide_control_mmhg = 2.0;
    parameter Real scrubber_gain_kg_s_mmhg = 0.00030;
    parameter Real scrubber_capacity_kg_day = 8.0;
    parameter Real greenhouse_co2_capacity_kg_day = 0.45;
    parameter Real greenhouse_light_transmission = 0.65;
    parameter Real crop_water_use_kg_day = 3.0;
    parameter Real crop_fresh_yield_capacity_kg_day = 0.65;
    parameter Real crop_biomass_capacity_kg = 36.0;
    parameter Real array_area_m2 = 24.0;
    parameter Real pv_efficiency = 0.22;
    parameter Real pv_temperature_factor = 0.90;
    parameter Real array_normal_x = 0.0;
    parameter Real array_normal_y = 0.988;
    parameter Real array_normal_z = 0.156;
    parameter Real battery_capacity_kwh = 24.0;
    parameter Real battery_initial_energy_kwh = 18.0;
    parameter Real battery_charge_efficiency = 0.93;
    parameter Real battery_discharge_efficiency = 0.92;
    parameter Real battery_charge_limit_w = 5000.0;
    parameter Real battery_discharge_limit_w = 5000.0;
    parameter Real cabin_thermal_capacity_j_k = 8.0e6;
    parameter Real envelope_thermal_conductance_w_k = 180.0;
    parameter Real thermal_control_gain_w_k = 1800.0;
    parameter Real thermal_control_capacity_w = 8000.0;
    parameter Real critical_support_power_reference_w = 2200.0;
    parameter Real humidity_saturation_mass_kg_at_setpoint = 2.34;

    input Real direct_irradiance_w_m2 = 1361.0;
    input Real site_atmospheric_transmission = 0.72;
    input Real sun_visibility = 1.0;
    input Real sun_mount_x = 0.0;
    input Real sun_mount_y = 1.0;
    input Real sun_mount_z = 0.0;
    input Real ambient_temperature_k = 298.15;
    input Real external_water_makeup_kg_day = 0.0;

    Real oxygen_mass_kg(start=30.6, fixed=true, min=0.0);
    Real carbon_dioxide_mass_kg(start=0.50, fixed=true, min=0.0);
    Real cabin_water_vapour_kg(start=1.17, fixed=true, min=0.0);
    Real cabin_temperature_k(start=295.15, fixed=true, min=250.0);
    Real potable_water_inventory_kg(start=1200.0, fixed=true, min=0.0);
    Real crop_biomass_kg(start=20.0, fixed=true, min=0.0);
    Real battery_energy_kwh(start=battery_initial_energy_kwh, fixed=true, min=0.0);

    output Real cabin_po2_mmhg;
    output Real cabin_pco2_mmhg;
    output Real cabin_relative_humidity_percent;
    output Real cabin_temperature_c;
    output Real crew_oxygen_demand_kg_day;
    output Real oxygen_generation_kg_day;
    output Real co2_scrubbed_kg_day;
    output Real co2_limit_exceeded;
    output Real water_inventory_kg;
    output Real water_makeup_required_kg_day;
    output Real greenhouse_fresh_produce_kg_day;
    output Real food_solids_resupply_kg_day;
    output Real solar_array_power_w;
    output Real surface_irradiance_w_m2;
    output Real solar_incidence_cosine;
    output Real habitat_electrical_load_w;
    output Real battery_state_of_charge;
    output Real unserved_electrical_load_w;
    output Real life_support_power_margin_w;
    output Real power_service_fraction;
    output Real thermal_control_power_w;
    output Real cabin_thermal_status;

    Real crew_oxygen_demand_kg_s;
    Real crew_co2_generation_kg_s;
    Real greenhouse_light_fraction;
    Real site_surface_irradiance_w_m2;
    Real greenhouse_co2_uptake_kg_s;
    Real greenhouse_oxygen_generation_kg_s;
    Real co2_scrubber_removal_kg_s;
    Real oxygen_electrolysis_generation_kg_s;
    Real oxygen_total_supply_kg_s;
    Real water_electrolysis_use_kg_s;
    Real sabatier_co2_feed_kg_s;
    Real sabatier_water_recovery_kg_s;
    Real crew_water_demand_kg_s;
    Real crew_water_vapour_kg_s;
    Real greywater_recovery_kg_s;
    Real greenhouse_water_use_kg_s;
    Real greenhouse_transpiration_kg_s;
    Real cabin_condensate_kg_s;
    Real condensate_water_recovery_kg_s;
    Real water_net_rate_kg_s;
    Real crop_growth_kg_s;
    Real crop_harvest_kg_s;
    Real crew_food_solids_demand_kg_day;
    Real battery_bus_power_w;
    Real battery_energy_rate_kwh_s;
    Real available_pv_w;
    Real sun_direction_norm;
    Real array_alignment;
    Real array_incidence;
    Real thermal_control_w;
    Real thermal_control_request_w;
    Real energy_service_fraction;
    Real metabolic_heat_w;
    Real envelope_heat_flow_w;
    Real thermal_electric_load_w;
    Real base_electrical_load_w;
    Real electrolysis_electrical_load_w;
    Real scrubber_electrical_load_w;
    Real water_process_electrical_load_w;
    Real humidity_saturation_mass_kg;

  equation
    assert(crew > 0 and cabin_volume_m3 > 0.0 and array_area_m2 > 0.0,
      "LifeSupport requires positive crew, cabin volume and solar array area");
    assert(greywater_recovery_fraction >= 0.0 and greywater_recovery_fraction <= 1.0
      and condensate_recovery_fraction >= 0.0 and condensate_recovery_fraction <= 1.0,
      "Water recovery fractions must be in [0,1]");
    assert(direct_irradiance_w_m2 >= 0.0 and site_atmospheric_transmission >= 0.0
      and site_atmospheric_transmission <= 1.0 and sun_visibility >= 0.0
      and sun_visibility <= 1.0,
      "Solar inputs require nonnegative irradiance and transmission/visibility in [0,1]");

    cabin_po2_mmhg = oxygen_mass_kg * oxygen_specific_gas_constant_j_kg_k
      * cabin_temperature_k / cabin_volume_m3 / reference_pressure_mmhg_to_pa;
    cabin_pco2_mmhg = carbon_dioxide_mass_kg * carbon_dioxide_specific_gas_constant_j_kg_k
      * cabin_temperature_k / cabin_volume_m3 / reference_pressure_mmhg_to_pa;
    cabin_relative_humidity_percent = 100.0 * cabin_water_vapour_kg / humidity_saturation_mass_kg;
    humidity_saturation_mass_kg = humidity_saturation_mass_kg_at_setpoint
      * max(0.5, min(1.5, cabin_temperature_k / cabin_temperature_setpoint_k));
    cabin_temperature_c = cabin_temperature_k - 273.15;

    site_surface_irradiance_w_m2 = direct_irradiance_w_m2 * site_atmospheric_transmission;
    surface_irradiance_w_m2 = site_surface_irradiance_w_m2;
    crew_oxygen_demand_kg_s = crew * oxygen_use_kg_person_day / 86400.0;
    crew_co2_generation_kg_s = crew * carbon_dioxide_generation_kg_person_day / 86400.0;
    greenhouse_light_fraction = min(1.0, max(0.0,
      site_surface_irradiance_w_m2 * sun_visibility * greenhouse_light_transmission / 500.0));
    greenhouse_co2_uptake_kg_s = min(greenhouse_co2_capacity_kg_day / 86400.0
      * greenhouse_light_fraction, max(0.0, carbon_dioxide_mass_kg * 1.0e-5));
    greenhouse_oxygen_generation_kg_s = greenhouse_co2_uptake_kg_s * 32.0 / 44.0;
    co2_scrubber_removal_kg_s = energy_service_fraction
      * min(scrubber_capacity_kg_day / 86400.0,
        max(0.0, (cabin_pco2_mmhg - carbon_dioxide_control_mmhg)
          * scrubber_gain_kg_s_mmhg));
    sabatier_co2_feed_kg_s = 0.75 * co2_scrubber_removal_kg_s;
    oxygen_electrolysis_generation_kg_s = energy_service_fraction
      * min(crew_oxygen_demand_kg_s * 1.25,
        max(0.0, crew_oxygen_demand_kg_s - greenhouse_oxygen_generation_kg_s
          + (oxygen_setpoint_mmhg - cabin_po2_mmhg) * 0.00004));
    oxygen_total_supply_kg_s = oxygen_electrolysis_generation_kg_s
      + greenhouse_oxygen_generation_kg_s;
    der(oxygen_mass_kg) = oxygen_total_supply_kg_s - crew_oxygen_demand_kg_s;
    der(carbon_dioxide_mass_kg) = crew_co2_generation_kg_s
      - greenhouse_co2_uptake_kg_s - co2_scrubber_removal_kg_s;

    cabin_condensate_kg_s = min(0.00025, max(0.0,
      (cabin_relative_humidity_percent - 50.0) * 0.00008));
    crew_water_demand_kg_s = crew * water_use_kg_person_day / 86400.0;
    crew_water_vapour_kg_s = crew * crew_water_vapour_kg_person_day / 86400.0;
    greywater_recovery_kg_s = energy_service_fraction
      * greywater_recovery_fraction
      * max(0.0, crew_water_demand_kg_s - crew_water_vapour_kg_s);
    greenhouse_water_use_kg_s = crop_water_use_kg_day / 86400.0 * greenhouse_light_fraction;
    greenhouse_transpiration_kg_s = 0.70 * greenhouse_water_use_kg_s;
    condensate_water_recovery_kg_s = energy_service_fraction
      * condensate_recovery_fraction * cabin_condensate_kg_s;
    water_electrolysis_use_kg_s = electrolyzer_water_per_o2 * oxygen_electrolysis_generation_kg_s;
    sabatier_water_recovery_kg_s = energy_service_fraction
      * sabatier_water_per_co2 * sabatier_co2_feed_kg_s;
    water_net_rate_kg_s = external_water_makeup_kg_day / 86400.0
      + greywater_recovery_kg_s + condensate_water_recovery_kg_s
      + sabatier_water_recovery_kg_s - crew_water_demand_kg_s
      - greenhouse_water_use_kg_s - water_electrolysis_use_kg_s;
    der(potable_water_inventory_kg) = if potable_water_inventory_kg <= 0.0
      then max(0.0, water_net_rate_kg_s) else water_net_rate_kg_s;

    crop_growth_kg_s = 0.80 / 86400.0 * greenhouse_light_fraction
      * max(0.0, 1.0 - crop_biomass_kg / crop_biomass_capacity_kg);
    crop_harvest_kg_s = min(0.65 / 86400.0 * greenhouse_light_fraction,
      max(0.0, (crop_biomass_kg - 5.0) * 0.03 / 86400.0));
    der(crop_biomass_kg) = crop_growth_kg_s - crop_harvest_kg_s;
    greenhouse_fresh_produce_kg_day = crop_harvest_kg_s * 86400.0;
    crew_food_solids_demand_kg_day = crew * dry_food_solids_kg_person_day;
    food_solids_resupply_kg_day = crew_food_solids_demand_kg_day;

    sun_direction_norm = sqrt(max(1.0e-12,
      sun_mount_x^2 + sun_mount_y^2 + sun_mount_z^2));
    array_alignment = (sun_mount_x * array_normal_x
      + sun_mount_y * array_normal_y + sun_mount_z * array_normal_z)
      / sun_direction_norm;
    array_incidence = min(1.0, max(0.0, array_alignment));
    available_pv_w = array_area_m2 * pv_efficiency * pv_temperature_factor
      * site_surface_irradiance_w_m2 * sun_visibility * array_incidence;
    energy_service_fraction = if battery_energy_kwh > 0.0 then 1.0
      else min(1.0, available_pv_w / max(1.0, critical_support_power_reference_w));
    solar_array_power_w = available_pv_w;
    solar_incidence_cosine = array_incidence;
    electrolysis_electrical_load_w = oxygen_electrolysis_generation_kg_s
      * electrolysis_energy_kwh_per_kg_o2 * 3600000.0;
    scrubber_electrical_load_w = 120.0 + co2_scrubber_removal_kg_s * 600000.0;
    water_process_electrical_load_w = 220.0 + greenhouse_water_use_kg_s * 3000000.0;
    base_electrical_load_w = 1650.0;
    metabolic_heat_w = crew * 115.0;
    envelope_heat_flow_w = envelope_thermal_conductance_w_k
      * (ambient_temperature_k - cabin_temperature_k);
    thermal_control_request_w = min(thermal_control_capacity_w, max(-thermal_control_capacity_w,
      thermal_control_gain_w_k * (cabin_temperature_setpoint_k - cabin_temperature_k)
        - envelope_heat_flow_w - metabolic_heat_w));
    thermal_control_w = thermal_control_request_w * energy_service_fraction;
    der(cabin_water_vapour_kg) = crew_water_vapour_kg_s
      + greenhouse_transpiration_kg_s - cabin_condensate_kg_s;
    der(cabin_temperature_k) = (thermal_control_w + envelope_heat_flow_w + metabolic_heat_w)
      / cabin_thermal_capacity_j_k;
    thermal_electric_load_w = if thermal_control_request_w >= 0.0
      then thermal_control_request_w / 2.5 else -thermal_control_request_w / 3.0;
    thermal_control_power_w = thermal_electric_load_w;
    habitat_electrical_load_w = base_electrical_load_w + electrolysis_electrical_load_w
      + scrubber_electrical_load_w + water_process_electrical_load_w + thermal_electric_load_w;

    battery_bus_power_w = if available_pv_w >= habitat_electrical_load_w then
      (if battery_energy_kwh < battery_capacity_kwh then
        -min(battery_charge_limit_w, available_pv_w - habitat_electrical_load_w) else 0.0)
      else if battery_energy_kwh > 0.0 then
        min(battery_discharge_limit_w, habitat_electrical_load_w - available_pv_w)
      else 0.0;
    battery_energy_rate_kwh_s = if battery_bus_power_w >= 0.0
      then -battery_bus_power_w / battery_discharge_efficiency / 3600000.0
      else -battery_bus_power_w * battery_charge_efficiency / 3600000.0;
    der(battery_energy_kwh) = if battery_energy_kwh <= 0.0 and battery_energy_rate_kwh_s < 0.0
      then 0.0 else if battery_energy_kwh >= battery_capacity_kwh and battery_energy_rate_kwh_s > 0.0
      then 0.0 else battery_energy_rate_kwh_s;
    battery_state_of_charge = max(0.0, min(1.0, battery_energy_kwh / battery_capacity_kwh));
    unserved_electrical_load_w = max(0.0, habitat_electrical_load_w
      - available_pv_w - battery_bus_power_w);
    life_support_power_margin_w = available_pv_w + battery_bus_power_w - habitat_electrical_load_w;
    power_service_fraction = energy_service_fraction;

    water_inventory_kg = potable_water_inventory_kg;
    water_makeup_required_kg_day = max(0.0, -water_net_rate_kg_s * 86400.0);
    crew_oxygen_demand_kg_day = crew_oxygen_demand_kg_s * 86400.0;
    oxygen_generation_kg_day = oxygen_total_supply_kg_s * 86400.0;
    co2_scrubbed_kg_day = co2_scrubber_removal_kg_s * 86400.0;
    co2_limit_exceeded = if cabin_pco2_mmhg > carbon_dioxide_limit_mmhg then 1.0 else 0.0;
    cabin_thermal_status = if cabin_temperature_k >= 293.15 and cabin_temperature_k <= 298.15
      then 1.0 else 0.0;
  end LifeSupport;
end Habitat;
