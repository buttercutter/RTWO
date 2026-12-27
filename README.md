# RTWO

A simple implementation of [A plasmonic meta-rotary travelling-wave oscillator with ultrahigh phase accuracy and figure of merit](https://www.nature.com/articles/s41377-025-01966-z)

STATUS:
- GF180MCU and IHP SG13G2 layer mapping are done.
- EM simulation is done for all submodules (`block_A` and `block_top_corner` are simulated using AWS Palace, while `block_xover` is simulated using openEMS due to gmsh 3D meshing issue)
- Full reconstructed S-param touchstone is exported.

TODO:
- Spice simulation for the gm-cells

Note:
- All `*_simplified.gds` files are using [setupEM](https://github.com/VolkerMuehlhaus/setupEM) GUI `Tools -> Simplify GDS ...` utility.

Credit: [Tuomas Sorakivi](https://www.linkedin.com/in/tuomas-sorakivi-7504612/) for major contribution on gdslayout code, [Luighi Vitón Zorrilla](https://linkedin.com/in/luighiviton) for advices on GF180MCU layer mapping, [Volker Mühlhaus](https://linkedin.com/in/volker-m%C3%BChlhaus-4947508) for advices on AWS Palace pipeline setup
