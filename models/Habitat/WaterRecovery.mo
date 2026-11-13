within Habitat;
model WaterRecovery "Potable-water buffer driven by the station mass balance"
  parameter Real initial_inventory_kg = 1200.0;
  input Real net_water_rate_kg_s = 0.0;
  output Real inventory_kg(start=initial_inventory_kg, fixed=true, min=0.0);
  output Real make_up_required_kg_day;
equation
  assert(initial_inventory_kg >= 0.0,
    "Water storage cannot start with a negative inventory");
  der(inventory_kg) = if inventory_kg <= 0.0
    then max(0.0, net_water_rate_kg_s) else net_water_rate_kg_s;
  make_up_required_kg_day = max(0.0, -net_water_rate_kg_s * 86400.0);
end WaterRecovery;
