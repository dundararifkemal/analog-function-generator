# Footprint and 3D review — Rev D

The editable board uses project-local nominal through-hole footprints. Their geometry is not an imported official KiCad or supplier model, and no STEP files are included. The authoring environment could not download the raw library or run KiCad. The following official family references are procurement and substitution candidates only; verify the exact ordered part before replacing footprints and rerun routing, ERC and DRC:

- [Package_DIP library](https://gitlab.com/kicad/libraries/kicad-footprints/-/tree/master/Package_DIP.pretty): DIP-8_W7.62mm; verify socket body and lead/drill sizes.
- [Resistor_THT library](https://gitlab.com/kicad/libraries/kicad-footprints/-/tree/master/Resistor_THT.pretty): axial resistor, nominal 7.62 mm pitch.
- [Capacitor_THT library](https://gitlab.com/kicad/libraries/kicad-footprints/-/tree/master/Capacitor_THT.pretty): confirm actual 47 nF film, 100 nF and 1 µF package pitches; nominal PCB pitch 5.08 mm.
- [Diode_THT library](https://gitlab.com/kicad/libraries/kicad-footprints/-/tree/master/Diode_THT.pretty): DO-35, 7.62 mm pitch; check cathode orientation.
- [Phoenix terminal block footprint library](https://kicad.github.io/footprints/TerminalBlock_Phoenix.html): MKDS 2- and 3-pin 5.08 mm pitch families. The official envelope can differ from the local 8.6 mm-depth body (for example 9.8 mm nominal depth in the library). Drill diameter, enclosure access, and pin numbering/orientation require rechecking. The local board defines pin 1 from the left in board view, and wire entry at the edge; a substituted 180° standard footprint may reverse the pin order.
- [KiCad 3D library](https://kicad.github.io/packages3d/): use actual STEP models associated with the chosen official footprints and verify enclosure/socket/heights in KiCad's 3D viewer. No physical 3D assembly has been validated here.

The conventional red/blue board previews are geometry visualizations. The connected schematic is a documentation drawing (SVG/PNG); the editable net-label schematic is the electrical source. They are not native CAD screenshots or an additional editable wired KiCad file. Do not manufacture until library substitution or exact purchased-part fit, native checks, and vendor-model/bench behavior are confirmed.
