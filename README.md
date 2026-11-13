# Habitat Marte

A metre-scale LunCoSim engineering study of Brazil's Habitat Marte analog
research station in the Caatinga of Rio Grande do Norte. The site model is
informed by public photographs and descriptions; the rover, field PV system,
and life-support plant are proposed study equipment, not claims about hardware
currently installed at Habitat Marte.

![Habitat Marte study site](renders/luncosim-editor-preview.png)

Open this folder in LunCoSim with Open Twin. The USD scene composes the copied
four-wheel Summer Space School skid rover, a fixed solar source over red site
terrain, an 84° horizontal site overview and 90° front rover camera, plus
connected life-support and power models.

## Included systems

- A restrained field-site layout with three linked insulated modules, a
  fully glazed greenhouse and aquaponics benches, utilities, water vessels,
  weather and communications mast, and a fixed 12-module PV field.
- A visible ECLSS service skid with air-revitalization cabinets, oxygen/process
  gas receivers, potable- and grey-water vessels, service manifolds, and a
  radiator rack tied conceptually to the habitat model.
- The Summer Space School four-wheel skid-steer rover with a battery bus,
  sunlight tracker, working photovoltaic component, and rover cameras.
- A Modelica life-support model with cabin oxygen and carbon-dioxide balances,
  CO₂ removal, greenhouse gas exchange and crop stock, humidity and condensate
  recovery, water inventory and makeup demand, cabin thermal control, PV power,
  battery energy, atmospheric derating, and unmet-load outputs.
- The station model converts the Sun probe's extra-atmospheric irradiance to a
  clear-sky surface value before calculating greenhouse light and array power.
  The rover keeps its own local Sun probe, 1.2 m² photovoltaic panel, and
  battery bus; its effective field efficiency includes the same clear-sky
  derating assumption.
- Habitat outputs, including crew atmosphere, water, surface irradiance, solar
  power, and battery state, are available as model telemetry. The source is
  `models/Habitat/package.mo`.
- A soft Caatinga daylight environment shows through the greenhouse glazing
  and provides diffuse sky fill while the authored Sun keeps its hard shadows.

The station description is based on online images and documented activities:
greenhouse crop research, aquaponics, water reuse, and sustainable energy.
[CAPES / Brazilian Ministry of Education](https://www.gov.br/capes/pt-br/assuntos/noticias/habitat-marte-uma-estacao-de-pesquisa-sobre-o-planeta-vermelho-no-sertao)
describes the site and research context. Public photos do not establish
surveyed building dimensions, installed solar capacity, or a Habitat Marte
rover. The geometry and proposed equipment are labelled as study assumptions
in [the design basis](engineering/design-basis.md).

## Model limits

This is a conceptual systems study. The crew count, cabin volume, water and
power equipment sizing, greenhouse rates, fixed-array efficiency, and battery
capacity are explicit assumptions, not flight hardware specifications. Solar
transmission is a constant clear-sky study factor, not a local weather or cloud
model. The reduced atmosphere model tracks oxygen and carbon dioxide partial
pressures; it does not simulate diluent-gas inventory, total-pressure control,
trace contaminants, fire response, microbiology, or detailed crew physiology.
Crop output is supplemental fresh produce, not a complete diet. Numerical
results support the equations at the stated inputs; they do not certify a safe
or flight-ready life-support system.

## Files

- scenes/habitat_marte.usda — editable LunCoSim scene composition.
- assets/habitat_marte.glb — site geometry and materials.
- assets/environment/caatinga_day_sky.png — equirectangular sky and diffuse fill.
- source/habitat_marte.blend — editable Blender source.
- source/build_habitat_marte.py — repeatable visual builder.
- models/Habitat/package.mo — Modelica crew, atmosphere, water, crop, thermal,
  PV and battery model.
- models/School*.mo — copied Modelica components used by the school rover.
- results/ — current one-day nominal and site-power-loss Modelica traces.
- engineering/design-basis.md — ConOps, sources, assumptions, outputs and
  current fidelity limits.
- references.md — source and image references.

## Rebuild the visual asset

    blender --background --python source/build_habitat_marte.py
