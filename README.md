# Habitat Marte

A metre-scale LunCoSim engineering study of Brazil's Habitat Marte analog
research station in the Caatinga of Rio Grande do Norte. The site model is
informed by public photographs and descriptions; the rover, field PV system,
and life-support plant are proposed study equipment, not claims about hardware
currently installed at Habitat Marte.

![Habitat Marte study site](https://raw.githubusercontent.com/LunCoSim/habitat-marte/84bb4303a3323f6041a9ff62ecfc03f84c6b5aa4/renders/luncosim-editor-preview.png)

## Get started

This repository is a LunCoSim **Twin**: a project folder with a `twin.toml`,
the scene, and its models. You need LunCoSim and a copy of this folder.

### 1. Install LunCoSim

Download the latest nightly build for your platform from
[LunCoSim nightly builds](https://github.com/LunCoSim/lunco-sim-updates#latest-nightly-releases)
([all releases](https://github.com/LunCoSim/lunco-sim-updates/releases)).

| Platform | File | How to start it |
|---|---|---|
| Windows x86-64 | `LunCoSim-Windows-x86_64.msi` | Run the installer, then use the Start-menu shortcut |
| macOS Apple Silicon | `LunCoSim-macOS-Apple-Silicon.pkg` | Run the installer, then open `LunCoSim.app` |
| macOS Intel | `LunCoSim-macOS-Intel.pkg` | Run the installer, then open `LunCoSim.app` |
| Linux x86-64 | `LunCoSim-Linux-x86_64.AppImage` | `chmod +x LunCoSim-Linux-x86_64.AppImage`, then run it |

Nightly builds are unsigned prereleases, so your operating system may ask you
to confirm before it runs them.

### 2. Download the Twin

Clone the repository:

```sh
git clone https://github.com/LunCoSim/habitat-marte.git
```

Or, without Git, download the
[ZIP archive](https://github.com/LunCoSim/habitat-marte/archive/refs/heads/main.zip)
and unpack it.

### 3. Open the Twin in LunCoSim

1. Start LunCoSim.
2. Choose **File → Open Folder/Twin…** (or **Open Twin** on the welcome card).
3. Select the `habitat-marte` folder, the one that contains `twin.toml`.

LunCoSim loads the default scene, `scenes/habitat_marte.usda`, with the
station, greenhouse, solar field and rover.

You can also start LunCoSim straight into the scene from a terminal. Pass the
`.usda` file, not the folder:

```sh
/path/to/luncosim --scene /path/to/habitat-marte/scenes/habitat_marte.usda
```

### 4. Run the station model

1. In the Twin browser, open the `Habitat.LifeSupport` model
   (`models/Habitat/package.mo`).
2. Use **Fast Run** with a duration of 24 hours for the baseline.
3. Duplicate the run with solar power removed, then compare battery charge and
   unmet electrical load for both runs in **Graphs**.

`results/` holds the saved nominal and site-power-loss traces from this study.
New to LunCoSim? See the
[documentation](https://luncosim.github.io/luncosim-docs/).

## What is in the scene

The USD scene composes the Lunokhod II Field Rover (the eight-wheel,
Lunokhod 2-inspired rover copied from Summer Space School), a fixed solar source over red site
terrain, an 84° horizontal site overview and 90° front rover camera, plus
connected life-support and power models.

## Included systems

- A restrained field-site layout with three linked insulated modules, a
  fully glazed greenhouse and aquaponics benches, utilities, water vessels,
  weather and communications mast, and a fixed 12-module PV field.
- A visible ECLSS service skid with air-revitalization cabinets, oxygen/process
  gas receivers, potable- and grey-water vessels, service manifolds, and a
  radiator rack tied conceptually to the habitat model.
- The Lunokhod II Field Rover: the eight-wheel, skid-steer, Lunokhod
  2-inspired rover copied from Summer Space School (its `authentic`
  variation), with a battery bus, a 2.0736 m² photovoltaic panel and its
  camera mast payload.
- A Modelica life-support model with cabin oxygen and carbon-dioxide balances,
  CO₂ removal, greenhouse gas exchange and crop stock, humidity and condensate
  recovery, water inventory and makeup demand, cabin thermal control, PV power,
  battery energy, atmospheric derating, and unmet-load outputs.
- The station model converts the Sun probe's extra-atmospheric irradiance to a
  clear-sky surface value before calculating greenhouse light and array power.
  The rover's own panel and battery bus are separate from the station
  model; the panel uses the engine solar-panel component's 30% efficiency.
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
- models/School*.mo — copied Modelica components used by the Lunokhod II rover.
- results/ — current one-day nominal and site-power-loss Modelica traces.
- engineering/design-basis.md — ConOps, sources, assumptions, outputs and
  current fidelity limits.
- references.md — source and image references.

## Rebuild the visual asset

    blender --background --python source/build_habitat_marte.py
