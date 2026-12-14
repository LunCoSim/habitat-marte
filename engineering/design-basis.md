# Habitat Marte study design basis

## Intent and operations

This Twin is a conceptual engineering study of an Earth-based Mars analog
field station. It supports visual review, a basic driveable rover, and
first-order ECLSS and site-power trades. It is not an operational procedure or
a crew-safety tool.

The geodetic anchor uses Caiçara do Rio do Vento municipal-seat coordinates and
elevation as an approximation for the rural station area. It is not a surveyed
Habitat Marte pad position or building plan.

Nominal scenario: four people occupy a 120 m³ insulated analog habitat; crops
in the greenhouse provide a small fresh-produce supplement; crew respiration
adds CO₂ and consumes O₂; a scrubber and crop exchange remove CO₂; electrolysis
and photosynthesis supply oxygen; humidity condensate, greywater, and a
Sabatier path return water; a fixed PV array and battery provide station power.
The user can change irradiance, solar visibility, ambient temperature, and
external water makeup as Modelica inputs.

## Architecture and interfaces

Habitat.LifeSupport is a continuous Modelica model. It takes the environment
probe's extra-atmospheric solar irradiance (W/m²), a clear-sky site transmission
factor, sun visibility (0–1), the Sun direction in the site frame, ambient
temperature (K), and external water makeup (kg/day). It computes a reduced
surface irradiance before applying visibility and fixed-array incidence to the
greenhouse and station PV calculations. The atmosphere factor is a constant
study assumption, not a weather or cloud simulation. Outputs include oxygen and
CO₂ partial pressure, relative humidity, cabin temperature, CO₂ removal, water
inventory and makeup demand, crop produce, surface irradiance, PV output,
electrical load, battery state of charge, thermal power, and unserved load.

The scene PV geometry is twelve approximately 1.82 m × 1.08 m framed modules.
The Modelica array uses a rounded 24 m² effective area and 22% reference
efficiency. The clear-sky atmospheric transmission input is 0.72, reducing the
1361 W/m² extra-atmospheric reference to 979.92 W/m² before visibility and
incidence. This single factor is a site-study assumption, not a measured
Habitat Marte weather value. The rover is the Lunokhod II Field Rover, the
eight-wheel, skid-steer, Lunokhod 2-inspired rover copied from Summer Space
School in its `authentic` variation. It carries a 2.0736 m² solar panel on
the engine solar-panel component (30% efficiency, temperature-dependent
power), a battery bus and a camera mast. The rover and its ratings are
proposed study equipment and do not stand in for documented Habitat Marte
equipment.

The overview camera has an 84° horizontal field of view; the front rover
camera is 90° for terrain inspection.

The visual ECLSS skid has weather-sealed air-revitalization cabinets,
oxygen/process-gas receivers, potable- and grey-water vessels, segregated
water and gas manifolds, service displays, and an external radiator rack. These
are conceptual visual analogs for the reduced Modelica balances and loads;
they are not component-level performance models or documented station
hardware.

## Reference inputs

| Quantity | Model value | Basis and status |
|---|---:|---|
| Crew | 4 people | Study assumption |
| Cabin volume | 120 m³ | Study assumption |
| O₂ consumption | 0.84 kg/person-day | NASA nominal life-support mass-flow reference; applied as a crew-average constant |
| CO₂ production | 1.00 kg/person-day | NASA nominal life-support mass-flow reference |
| Food solids | 0.62 kg/person-day | NASA nominal life-support mass-flow reference; reported separately from fresh crop mass |
| O₂ partial pressure target | 150 mmHg | Midpoint of NASA OCHMO 145–155 mmHg normoxia range |
| CO₂ control point / limit | 2 / 3 mmHg | 2 mmHg is a controller study setpoint; NASA OCHMO reports a maximum average one-hour ppCO₂ of 3 mmHg |
| Cabin temperature target | 22 °C | Inside NASA OCHMO 20–25 °C crew performance zone |
| Relative humidity control point | 50% | Inside NASA OCHMO 30–60% crew performance zone |
| Gross water use | 5 kg/person-day | Study assumption for this reduced loop; excludes the full NASA 30.74 kg/person-day logistics breakdown |
| Greywater / condensate recovery | 85% / 90% | Study assumptions, not measured station performance |
| Sabatier product ratio | 0.818 kg H₂O/kg CO₂ | Stoichiometric mass ratio for CO₂ + 4H₂ → CH₄ + 2H₂O; applied to 75% of scrubber flow as a study pathway |
| Electrolysis energy | 5.3 kWh/kg O₂ | Generic study assumption; not a selected or qualified electrolyzer |
| PV effective area / efficiency | 24 m² / 22% | Study assumptions; geometry is about 23.6 m² gross module area |
| Clear-sky solar transmission | 0.72 | Constant site-study assumption applied to the extra-atmospheric Sun probe; not measured or weather dependent |
| Rover panel | 2.0736 m² / 30% efficiency | Proposed study rover; engine solar-panel component defaults with its temperature coefficient |
| Battery | 24 kWh; initial 18 kWh | Study assumption, with 93% charge and 92% discharge efficiency |
| Greenhouse CO₂ uptake | up to 0.45 kg/day | Study assumption; reduced light-dependent uptake, not a crop-specific measurement |
| Fresh produce | up to 0.65 kg/day | Study assumption and a supplemental yield, not complete food closure |
| Habitat base electrical load | 1.65 kW | Study assumption, excluding explicitly computed electrolysis, scrubber, water and thermal loads |

NASA reports that ISS ECLSS demonstrated 98% total water recovery. This model
does not reproduce the ISS Water Recovery System; its greywater and humidity
recovery fractions remain separate, lower study inputs.

## Verification status

The Modelica source compiled in LunCoSim and completed a one-day nominal-input
solve at 1361 W/m² extra-atmospheric irradiance, transmission 0.72, visibility
1, Sun-array alignment cosine 0.988, and 298.15 K ambient temperature. The
final sample was:

- Surface irradiance after transmission: 979.92 W/m².
- O₂ partial pressure: 149.99997 mmHg.
- CO₂ partial pressure: 2.1370 mmHg.
- Relative humidity: 50.998%.
- Cabin temperature: 22.0 °C.
- Water inventory: 1194.02 kg from a 1200 kg initial store.
- Makeup required: 5.10 kg/day at zero external makeup.
- Fresh crop output: 0.447 kg/day.
- PV output: 4.601 kW; ECLSS electrical load: 3.122 kW.
- Battery state of charge: 100%; unserved load: 0 W.

The paired one-day dark-site-power-loss case uses the same Sun input with
visibility 0 and the Sun below the array horizon. PV is 0 W; the battery
reaches 0% state of charge, final unserved load is 4.657 kW, cabin O₂ falls to
136.79 mmHg, and CO₂ rises to 13.35 mmHg. This shows the reduced model's
response to loss of solar power; it is not a crew-safety assessment.

These are equation-level results at constant input conditions, not a full
day/night ephemeris run or a validated crop, water, or life-support plant. The
model omits dynamic crew activity, fail-safe operation, and a certified
atmospheric safety envelope. CO₂ threshold output is an instantaneous model
flag, not the NASA one-hour averaged measurement. The referenced rover
component was running in LunCoSim with an irradiance input and battery bus; its
panel temperature and orientation remain simplified study inputs.

## Sources

- NASA OCHMO, [OCHMO-TB-002 Environmental Control & Life Support System (ECLSS): Human-Centered Approach](https://www.nasa.gov/wp-content/uploads/2023/12/ochmo-tb-002-eclss.pdf), ppO₂, ppCO₂ and temperature / humidity reference values.
- NASA NTRS, [Life Support Requirements: Mass Breakdown](https://ntrs.nasa.gov/api/citations/20210013975/downloads/Life%20Support%20Presentation%20to%20Space%20Portal%2004_21_2021%20V2.pdf), nominal per-person-day O₂, CO₂ and food-solids reference mass flow.
- NASA, [Water Recovery Milestone on the International Space Station](https://www.nasa.gov/missions/station/nasa-achieves-water-recovery-milestone-on-international-space-station/), context for the 98% ISS water recovery milestone; not used as this model's recovery fraction.
- NASA Goddard, [Solar Irradiance Science](https://earth.gsfc.nasa.gov/climate/projects/solar-irradiance/science), reference for total solar irradiance near 1361 W/m² at 1 AU.
- CAPES, [Habitat Marte: uma estação de pesquisa sobre o planeta vermelho no sertão](https://www.gov.br/capes/pt-br/assuntos/noticias/habitat-marte-uma-estacao-de-pesquisa-sobre-o-planeta-vermelho-no-sertao), site setting and documented research activities.
- Nossa Ciência, [Pesquisadores estudam as relações entre Marte e o semiárido](https://nossaciencia.com.br/pesquisadores-estudam-as-relacoes-entre-marte-e-o-semiarido/), reported station footprint.
- Serviço Geológico do Brasil, [Caicara do Rio do Vento geological and municipal report](https://rigeo.sgb.gov.br/jspui/bitstream/doc/16949/1/rel_caicara_rio_vento.pdf), approximate municipal-seat coordinate and elevation used only as a site anchor, not a surveyed station location.
