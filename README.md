# Habitat Marte

An interactive, metre-scale visual study of Brazil's Habitat Marte analog
research station, prepared as a LunCoSim Twin.

Open this folder in LunCoSim with **Open Twin**. It opens in the USD Editor,
with the scene preview framed on the complete station site model: research and
crew modules, the BioHabitat greenhouse, aquaponics beds, solar panels,
rainwater storage, a communications mast, a small field rover, and the
semi-arid landscape around the compound.

![Habitat Marte displayed in the LunCoSim USD Editor](renders/luncosim-editor-preview.png)

The site and building dimensions are illustrative estimates from public
photographs and descriptions, not a survey or construction drawing. The model
uses real-world metre units for easy navigation; fine geometry and labels are
visual only.

## Files

- `scenes/habitat_marte.usda` — LunCoSim scene wrapper and GLB visual payload.
- `assets/habitat_marte.glb` — portable model used by the scene.
- `source/habitat_marte.blend` — editable Blender source.
- `source/build_habitat_marte.py` — repeatable model builder and GLB exporter.
- `references.md` — source facts and online image references.

## Rebuild the visual asset

```sh
blender --background --python source/build_habitat_marte.py
```

The script writes the GLB to `assets/habitat_marte.glb` and saves the Blender
source alongside it.
