# Vehicle concepts at 60?: work in progress

These files are candidates for issue #199. They are not ready for game use.
The built-in image generator made each candidate from its v2 source.
The export uses the v2 canvas size. The generator does not keep a fixed pixel grid.

The hulls and turrets do not match the complete vehicles. Their shapes and details differ.
The camera angle is a visual estimate. The parts need alignment and scale checks.
The old tank turret points left of the requested direction.
The 2x sheets compare only the straight views.
The other vehicles and views are not done.

Prompt: Redraw the same object at 60? above the ground. Show more top and less front.
Keep the design, colours, direction, parts and pixel-art style. Use a transparent background.
Keep a hull without a turret. Keep a turret without a hull.

The old tank turret retry points down. It adds hull details behind the turret.
The retry uses the complete candidate and the v2 turret as references.

The part retry uses each complete candidate as its reference.
The generator changes the scale and adds hull details to the turrets.
The parts do not yet align with the complete candidates.

The assembled candidates use the part retries as input. They use a larger canvas.
The generator changes details when it assembles the parts. The parts need a scale check.

The extract candidates use each assembled candidate as the reference.
Each hull and turret keeps approximately the position of that reference.
The tool changes pixels and returns a larger canvas than v2.
The parts need a native-size export and an alignment check.

## Straight parts

The straight parts use the same canvas and the same position.
The exports use the 128 × 128 px v2 canvas. The turret points south.
The other turret directions and vehicle views are not done.

The straight concepts for mrap, buggy, motorbike and van use 96 × 96 px canvases.
The front-left and side views remain open.

The 7 front-left concepts use the v2 canvas sizes. Side views and extra parts remain open.
