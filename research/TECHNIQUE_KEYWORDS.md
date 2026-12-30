# Technique keywords for first-person animal films (owner's rule, Dec 29 2026)
Never brief a shot with a vague word ("realistic", "scary", "pretty"). Name the exact technique, then build that.

| Vague | Say this | Used for |
|---|---|---|
| grass that moves | vertex-shader wind displacement, gusts weighted by height squared | meadow |
| realistic petals | parallel venation in polar coordinates + basal gradient + translucent BSDF | flowers |
| detailed flower | phyllotaxis (golden angle 137.5) with tubular 5-lobed disc florets, closed buds inside | hero flower |
| real bark | ridged multifractal noise, stretched vertically, bump + moss mask | tree |
| insect eyes | ommatidia: low-randomness Voronoi bump | bees |
| shiny wings | thin-film interference + Voronoi distance-to-edge veins | bees |
| depth | screen-space global illumination + ambient occlusion | everything |
| light in the hive | additive light-shaft mesh (volumetric scattering costs 16 s/frame on the GTX 1650) | hive |
| water | glass BSDF, IOR 1.333, fresnel rim; ripple displacement when it hits the lens | rain |
| swarm | flow-noise drift | gnats |
| camera feels alive | Catmull-Rom path, banking into turns, Perlin shake, motion blur, rack focus | first-person view |

Format: vertical, about 48 s, no narration, title "1 minute in the life of a ___", eyelid blinks hide cuts, paws/legs always in frame, a scare near the middle, first and last frame join into a loop.
Still to try: spring bones on antennae, inverse-kinematics foot planting, boids for flocks, marching cubes for caves, fluid simulation for splashes.
