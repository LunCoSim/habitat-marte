# Habitat Marte reference set

Reference lookup performed 12 November 2026. These public images and source
descriptions informed the analog-site context, semi-arid setting, greenhouse,
and water / energy systems. They are references for interpretation, not
measured construction drawings or evidence of installed equipment.

## Online images

![Habitat Marte's field modules](https://t.ctcdn.com.br/dj6fg4lmGUC0E-WNVeJCXs3pkN8%3D/1024x0/smart/i449609.jpeg)

[Canaltech: Habitat Marte analog station modules](https://canaltech.com.br/ciencia/projeto-habitat-marte-abre-inscricoes-para-missao-espacial-analoga-virtual-no-br-184584/)

[Canindé Soares photo story: Habitat Marte in the semi-arid interior of Rio
Grande do Norte](https://canindesoares.com/habitat-marte-um-espaco-de-possibilidades-no-interior-do-rio-grande-do-norte)

[R7: Habitat Marte researcher beside a field module](https://noticias.r7.com/brasilia/campus-party-professor-conta-como-simulou-solo-de-marte-no-sertao-do-rio-grande-do-norte-25032022/)

## Habitat Marte sources

- [CAPES / Brazilian Ministry of Education](https://www.gov.br/capes/pt-br/assuntos/noticias/habitat-marte-uma-estacao-de-pesquisa-sobre-o-planeta-vermelho-no-sertao):
  station location in rural Caiçara do Rio do Vento (RN) and research context,
  including greenhouse food production, aquaponics, continuous water supply
  and reuse, and sustainable energy.
- [Nossa Ciência](https://nossaciencia.com.br/pesquisadores-estudam-as-relacoes-entre-marte-e-o-semiarido/):
  reports a 56 m² station footprint; this is not a survey drawing.
- [UFRN Centre of Technology](https://ct.ufrn.br/habitat-marte-promove-missao-internacional/):
  project and station provenance.
- [Embrapa](https://www.embrapa.br/busca-de-noticias/-/noticia/105341508/embrapa-participa-de-sua-primeira-missao-espacial-analoga):
  2025 analog mission context in the semi-arid region.

## Life-support references

- NASA OCHMO, [OCHMO-TB-002 ECLSS Technical Brief](https://www.nasa.gov/wp-content/uploads/2023/12/ochmo-tb-002-eclss.pdf):
  O₂ partial-pressure and CO₂, temperature, and humidity guidance.
- NASA NTRS, [Life Support Requirements: Mass Breakdown](https://ntrs.nasa.gov/api/citations/20210013975/downloads/Life%20Support%20Presentation%20to%20Space%20Portal%2004_21_2021%20V2.pdf):
  nominal per-person-day inputs and outputs used for model O₂, CO₂ and
  food-solids flow values.
- NASA, [ISS water recovery milestone](https://www.nasa.gov/missions/station/nasa-achieves-water-recovery-milestone-on-international-space-station/):
  describes 98% total water recovery demonstrated on ISS. The Twin uses lower,
  separate study assumptions and does not reproduce the ISS water processor.
- NASA Goddard, [Solar Irradiance Science](https://earth.gsfc.nasa.gov/climate/projects/solar-irradiance/science):
  reference for total solar irradiance near 1361 W/m² at 1 AU. The Twin uses
  a separate, constant 0.72 atmospheric transmission assumption for its site
  surface estimate.
- Serviço Geológico do Brasil, [Caiçara do Rio do Vento municipal report](https://rigeo.sgb.gov.br/jspui/bitstream/doc/16949/1/rel_caicara_rio_vento.pdf):
  source for approximate municipal-seat coordinates and elevation used as a
  regional site anchor; the Habitat Marte pad position is not surveyed here.

## Rover model source

- The rover visual and vehicle assembly are copied from Summer Space School's
  `space-school-twin/sim/rovers/school_skid_rover.usda` into
  `assets/rovers/school_skid_rover.usda`. The scene selects its four-wheel
  skid-steer drivetrain, battery, solar generation, and basic motor thermal
  model. The seven required `School*.mo` component sources are copied into
  `models/` so the rover compiles within this Twin. This is a mission-study
  rover asset, not a documented Habitat Marte vehicle or a claim about
  equipment installed at the analog station.

The station's detailed equipment sizing, site arrangement, installed PV power,
and vehicle are not established by the sources above. Added engineering
hardware and its ratings are study assumptions documented in
engineering/design-basis.md.
