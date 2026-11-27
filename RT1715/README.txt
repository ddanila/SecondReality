Second Reality: RT1715 extraction
================================

Expansion plan: EXPANSION-PLAN.txt records the additional original effects,
Robotron adaptations, implementation order, music integration and release gates.
Implementation and commands for the optional expanded cuts are in EXPANSION.txt.
The main flight-and-credits cut remains the current focus:
  build/dos/RT1715.EXE         Latest 3D flight + all 21 credits (300000 cycles).
  build/dos/FLIGHT.EXE         Flight only, using the same current scene assets.
  build/robotron-preview.mp4   Latest full flight-and-credits recording.
Optional expansion builds preserve flight + credits as SHORT.EXE and provide
FLIGHT.EXE separately. They are isolated snapshots: rebuild them from build/dos
to include later main-cut changes. Build/capture directories and MP4s are local
generated artifacts, not committed media. Source, documentation, validation
summaries and reviewed reference images are versioned.

Current checkpoint (2026-10-16, branch rt1715)
--------------------------------------------
The Robotron presentation includes the protected-mode renderer, scenic close-up
flight, tangent-facing banked drone, differentiated materials and CRT shading,
and 21 technical cards synchronized to the original music. Later renderer
experiments and retained defaults are documented at the end of this file.
The finishing pass adds coverage-filtered markings, captured drive activity,
a photo-derived front badge, visual baselines and a checked release packager.
The current renderer bakes filtered markings, visible faces and projection on
the native host. It keeps the original images and music timing while running
at fixed 300000 DOSBox-X cycles (32 MiB). The previous profile used 600000.
The technical-tour pass groups credits by subsystem, adds explanatory diagrams
and short board reveals, refines material ramps and gives the closing card a
stationary fade. Its extracted release has passed unattended playback.
The component guide adds a source-model cutaway, component-linked diagrams,
clearer credit typography, a single-card host preview and a portable claim index.
Latest main-cut evidence is in benchmarks/label-screen.json; component-guide
and renderer evidence remain in benchmarks/component-guide.json and
benchmarks/substantial-rendering.json. The newest fixes stabilize the white disk
label and enlarge the final CRT prompt. Validation: 110 host tests, 1963 reviewed
motion frames, 14 fixed reference images and full headless DOS playback.

Start with assets/robotron/EDITING.txt and assets/robotron/presentation.json for
the current Robotron workflow. Validation evidence is tracked in
benchmarks/component-guide.json. The older generic city replacement workflow below
remains available separately.

Build outputs, source snapshots and video captures are local generated files,
not included in Git. Rebuilding needs the sibling 3d-models source assembly
selected by presentation.json, plus the host tools documented below. The tested
snapshot includes local model edits; source hashes are recorded in the generated
report and snapshot manifest. Pushing this branch does not publish those sibling
repository edits. All compilation/rendering runs on the host; DOSBox-X testing
runs headlessly and exits without confirmation dialogs.

The Robotron build is documented under "Robotron 1715M fly-through" below.
It replaces the city and goes directly to component/spec cards.
Robotron now defaults to the 32-bit protected-mode renderer. See "Protected-mode
renderer" below for the additional host compiler setup and benchmark commands.

Original extraction sequence: 3D city flyover -> original end-logo transition -> credit cards ->
music fade and return to DOS. The long ENDSCRL text scroller and all earlier
effects are omitted. All compilation, conversion, and OpenSCAD rendering
run on the HOST. DOSBox-X only executes the finished DOS programs.

Try the editable OpenSCAD/image/ASCII workflow from the repository root:

    python3 -m pip install -r RT1715/requirements.txt
    python3 RT1715/build.py --project RT1715/assets/example.json
    python3 RT1715/run.py

The example replaces two buildings with simple SCAD placeholders, keeps the
drone, renders two credit photos from those same SCAD sources, and builds a
new DOS credits player. It runs for approximately 76 seconds. Inspect host
previews and the conversion report in RT1715/build/prepared/ before running.

No final artwork is needed yet. Copy assets/example.json to your own JSON
file and replace its model paths, card images and text when ready. Paths in
the manifest are relative to the manifest's directory.

Build the original extracted visuals (without customization):

    python3 RT1715/build.py

The baseline needs Python 3, JWasm (OMF output), and Open Watcom wlink.
Customization also needs OpenSCAD CLI, Pillow >=10.1, and Open Watcom wcc
with its DOS headers and libraries. The build searches PATH and the native
toolchain in a sibling msdos checkout. To select tools:

    python3 RT1715/build.py --jwasm /path/to/jwasm --wlink /path/to/wlink

JWASM, WLINK, WCC, OPENSCAD and WATCOM environment variables are accepted.
Additional options: --wcc, --openscad, --watcom-root (installation containing
h/ and lib286/dos/). No compiler, modeler or converter runs in the guest.

Asset manifest (version 1)
--------------------------
Model entries accept:

    {"slot": 2, "scad": "models/tower.scad",
     "color": 64, "shades": 32, "rotate_z": 0}

  slot       Existing U2E mesh number, 1..42. Each may occur only once.
             Slot 28 ("s01", the drone) is protected and cannot be replaced.
  scad       Source OpenSCAD file. include/use dependencies work normally.
  color      First palette index in the existing city palette (default 64).
  shades     Ramp length: 1, 8, 16 or 32 (default 32). Entries 252..255 are
             reserved. Useful existing ramps include 64/32 blue, 128/32 red,
             160/32 orange and 192/32 cyan; inspect the DOS capture.
  rotate_z   Rotation in degrees before fitting (default 0).

SCAD is Z-up. The converter exports binary STL, deduplicates vertices,
generates face normals and eight painter-order lists, and writes native
U2E geometry. It uniformly scales the model to fit the original object's
geometry bounds, centers it in X/Y and puts its bottom on the original Z
floor. This preserves proportions; narrow/short objects leave empty space.
The original object name/slot, camera path and instance transforms stay.
All instances that use a replaced mesh share its replacement.

Find mesh IDs/names/bounds with:

    python3 RT1715/prepare.py --inventory

A custom build also writes build/prepared/scene-inventory.json.

Keep models simple: at most 500 triangles and 491 geometry vertices per
mesh. The whole replacement set is limited to 1000 triangles and a
conservative estimated 64 KiB of additional mesh memory. Use low $fn on
cylinders/spheres and simplify bevels. These checks are not a frame-rate
guarantee; review the full flyover in DOSBox-X after changing geometry.

STL carries geometry, not OpenSCAD materials. Each replacement currently
uses one original palette ramp, with flat shading. It has no textures or
transparency. The original renderer uses painter ordering, not a z-buffer:
interpenetrating/complicated concave geometry may show ordering artifacts.
The eight sort lists use the original converter's farthest-vertex depth
ordering. Changing buildings does not recalculate the flight route.

Credit entries accept either an existing rendered image:

    {"image": "photos/tower.png",
     "lines": ["Model by Alice", "Code by Bob"], "hold_frames": 200}

or a render generated automatically on the host:

    {"render_model": "models/tower.scad",
     "lines": ["RT1715", "OpenSCAD city"], "hold_frames": 200}

  image/render_model  Choose exactly one. Images may be PNG, JPEG or other
                      Pillow-supported formats. Rendered models use the
                      OpenSCAD CLI in offscreen mode, at 960x600.
  lines               1..4 strings; printable ASCII (codes 32..126), up to
                      50 characters per line. Lowercase and punctuation
                      work. Newlines/tabs/control characters are rejected;
                      use separate list entries for separate lines.
  hold_frames         Stable display duration in VGA refresh frames,
                      excluding transitions; 1..4200, default 200 (~3 s).
  camera              Optional list of 6 or 7 OpenSCAD camera parameters,
                      only with render_model. By default viewall/autocenter
                      frame the whole model. These are credit-render camera
                      settings; they do not alter the flyover camera.

The credit image is center-cropped/resized to 160x100 and quantized to 240
colors. Each card has its own palette. The other 16 palette entries are
reserved for grayscale captions. Pillow's bundled scalable font renders
ASCII on the host with no external font dependency; long lines shrink to
fit. Short lines look better. Previews show the final aspect-correct layout.
The DOS player retains the original split-screen/slide transition formulas.

There may be 1..99 cards. Their order is the manifest order. Shortening the
card list shortens the demo: music remains continuous and fades at the end.
Use run.py --timeout 900 (or longer) for a long credit sequence.

Generated CARDxx.CRD files contain a CRD1 header, 768 bytes of 6-bit VGA
palette, a 320x200 caption panel (indices 0..15), and a 160x100 picture
(indices 16..255). CRED.IDX selects cards and hold durations. These files
are build outputs; edit the manifest/source assets instead.
Animated cards use CRD2 with the same base layout, followed by little-endian
uint16 frame count and reveal duration in centiseconds, then count * 16000
picture bytes using the shared palette. The DOS player streams one frame at
a time into its existing buffer; static cards remain CRD1.

Run and test headlessly:

    python3 RT1715/run.py

This uses DOSBox-X with SDL dummy video AND audio drivers, so no window or
host audio is produced. The emulated sound card still runs and its output
is recorded. AVI, WAV, emulator log, and result.json go into a timestamped
RT1715/capture directory. A run has a 300-second timeout. The runner checks
the DOS exit status and sustained non-silent audio. Review AVI captures to
check visuals. DOSBox-X splits video files when the display mode changes.
No desktop screenshots or UI automation are required. The configuration sets
"quit warning = false" and chooses the config directory without prompting.
The runner isolates the emulator session; timeout or Ctrl-C kills and reaps
that child without entering its native confirmation-dialog handler.
DOSBox-X documents this switch at https://dosbox-x.com/wiki/Home .

The original illustrated-card cut runs for approximately 175 seconds.
The two-card example runs for approximately 76 seconds.

The capture command is DOSBox-X's built-in DX-CAPTURE /V /A /-D:
https://dosbox-x.com/wiki/DOSBox%E2%80%90X%E2%80%99s-Supported-Commands

Output and dependencies
-----------------------
build/dos is the self-contained DOS directory. Run RT1715.EXE there with a
386+ CPU, VGA, EMS, and a Sound Blaster Pro at port 220h, IRQ 7, DMA 1.
The supplied DOSBox-X configuration uses a 486, VGA, 32 MB RAM and an adaptive
CPU budget (cycles=max 95%). Setup is fixed, with no menu and no looping.

MAIN/U2.ASM has an optional RT1715 build path. The original full-demo path
remains available when RT1715 is not defined. SETUP.INC supplies the sound
configuration; SEQUENCE.INC selects and orders the three effect programs.
The build translates a few TASM syntax differences into generated
build/RT1715.ASM, assembles it, and links it with the existing STMIK object.

The demo host is rebuilt from source. With --project, credits.c is also
compiled on the host to CRED.EXE, and the selected city meshes are regenerated
by scene.py. The city renderer, end-logo effect and STMIK music player reuse
the original executables/object; none is binary-patched. Without --project,
the original CRED.EXE is used too. Original sources and artwork remain here:

  City:       VISU/C/U2E.C; renderer in VISU/*.ASM and VISU/VISU.C
  City data:  MAIN/DATA/U2E.001 through .042 (geometry), .00M (materials
              and palette), .0AA (animation list), .0AB (animation stream)
  Authoring:  VISU/C/SCENE/U2E.* and 3DS/ (may differ from runtime assets)
  End logo:   END/END.C, END/ASM.ASM, END/PIC.LBM and END/PIC.UH
  Credits:    CREDITS/MAIN.C, CREDITS/TWEAK.ASM, CREDITS/PICS/*.LBM,
              CREDITS/FONA.INC and CREDITS/INCLUDE.ASM / INCLUD2.ASM
  Host/DIS:   MAIN/U2.ASM, MAIN/U2A.ASM, MAIN/COPPER.ASM, DIS/DISINT.ASM
  Music:      MAIN/MUSIC0.S3M; MAIN/STARTMUS.C; MAIN/STMIK.300

The new credit player is RT1715/credits.c. Its VGA implementation and
transitions follow the original CREDITS sources. It loads prepared card data
at runtime, so images/text can change without editing the C source. It logs
each card and successful completion to CRED.LOG. The headless runner checks
that log for custom builds as well as checking DOS exit and recorded audio.
build/assets.json and build/prepared/report.json record source paths,
hashes, counts and the protected assets. With --project, U2E.028, .00M
and .0AA match the originals, preserving drone geometry, palette and scene
mapping. The separate --robotron mode replaces the scene mapping/palette.
U2E.0AB also stays exact with the default visibility mode (original).

Format and validation tests:

    python3 -m unittest discover -s RT1715 -v

The original renderer's legacy makefiles still require adaptation if we
later change its rendering code. Geometry conversion and new credits do
not require rebuilding that renderer.

Music starts at order 18 (decimal, zero-based) of MUSIC0.S3M. The city
waits for the following order before starting its animation. Music runs
continuously through the logo and credits. REALITY.FC is rebuilt as a
16-byte offset header plus MUSIC0 only; MUSIC1 is not part of this cut.

The repository's root README.md and UNLICENSE contain the public-domain
release terms. Original art, code, and music are by Future Crew.

City visibility preparation
---------------------------
The project may set "visibility": "original" (default) or "static". The
example explicitly selects static. The host rewrites U2E.0AB; the DOS city
executable stays unchanged. Camera records, moving-object records (including
the drone), frame count and FOV values are preserved.

Static mode initializes 51 city object instances at their recovered fixed
poses on the first frame and keeps them enabled throughout. The renderer
still clips and draws them normally. This removes their original baked
visibility restrictions, including when replacement geometry reveals more
of the surroundings. It increases rendering work, so inspect captures for
performance and painter-order artifacts when changing models.

This is not yet unrestricted camera-path editing. Six moving instances
(2, 28, 35, 51, 52, 57; instance IDs, not mesh slots) retain their original
visibility. The exporter omitted motion while objects were hidden; those
missing poses cannot be recovered exactly from U2E.0AB. A new path revealing
those intervals needs source animation or explicitly authored replacement
tracks. Static classification is inferred from constant visible poses; it
cannot prove an object never moved while hidden. This mode is intended for
the supplied city data, not arbitrary animation streams.

animation.py decodes and rewrites the stream on the host. The preparation
report lists the affected instances. Tests compare all retained camera and
moving-object records and all originally visible static poses frame by
frame. A future host visibility bake can reduce work again after geometry,
complete motion tracks and the new camera path are settled.

Robotron 1715M fly-through
--------------------------
Use Python 3.11 or newer for the optional Robotron asset tools. From the repo root:

    python3 -m venv RT1715/build/host-python
    RT1715/build/host-python/bin/pip install -r RT1715/requirements-robotron.txt
    RT1715/build/host-python/bin/python RT1715/build.py --robotron
    python3 RT1715/run.py

--robotron defaults to ../3d-models/models/robotron-1715m. Supply another
canonical model directory after the option if needed. Its browser/model.json
and exported STL files must be present; each consumed mesh hash is checked.
The sibling 3d-models and dac repositories are read only. OpenSCAD, mesh
conversion, image rendering, assembly and compilation all run on the host.
Only playback runs in headless DOSBox-X.

This mode replaces the city geometry, scene-instance mapping, palette ramps
and animation stream, retaining the byte-exact drone mesh. robotron_lod.py
contains deliberate exterior panel/frame and dished-keycap LODs in the
canonical assembly coordinates. These replace destructive convex-hull
simplification of perforated thin shells. The curved CRT perimeter meets a
fitted surround and front housing lip. Drive fronts include loading slots,
horizontal door levers, grip ridges, moulding seams and red LED lenses.
Fine vents and internal electronics remain simplified in the realtime LOD;
credit photographs use the detailed canonical model exports.

Key legends come from browser/model.json (including shifted symbols and
arrow keys); blank source legends stay blank. legends.py rasterizes them
with Pillow's bundled font plus compact symbol bitmaps, merges pixel runs,
and converts them to polygons on the dished tops. Each marked key shares one
object with its ink; a small depth bias keeps the marks on the plastic.
Control keys use the blue-grey palette. Marks remain limited by 320-pixel VGA
resolution, especially in the distance.

The Robotron renderer is host-linked with Watcom's signed-char / cdecl ABI
and JWasm. renderer.py rebuilds the player, loader, transforms/projection,
data and DIS interface. painter.c now transforms each object once and feeds
depth.c: a per-pixel, 16-bit reciprocal-depth rasterizer using 128 KB of EMS.
Projected vertices and scanline gradients are cached. VGA planes are selected
once per triangle, and pixel addresses advance incrementally.
Faces no longer depend on centroid sorting for visibility. Near-plane and
screen clipping use consistent edge intersections; the original letterboxed
viewport and drone Gouraud shading are retained. Key legends use a one-unit
depth bias. Finite depth precision still requires care with coplanar surfaces.
The 386 arithmetic kernel uses a signed 64-bit product and hardware division
for bounded 32-bit results in projection, clipping and interpolation.

Robotron meshes omit the obsolete eight precomputed sort lists, reserve slot
28 for the unchanged drone, and share transform scratch buffers. The animation
uses an 8 KB streaming buffer with a host-enforced 4 KB maximum encoded frame.
EMS keeps the depth buffer out of the conventional/upper memory used by models.
DOSBox-X uses a 486 dynamic core, fixed 600000 cycles and 32 MB, headless only.
The adaptive CPU budget compensates for depth testing and finer close-up meshes;
close-ups are still more expensive than overview shots.

assets/robotron/flight.json contains independent camera eye/target and drone
position tracks in canonical millimetres. Time-aware cubic Hermite curves
keep movement continuous through waypoints. A camera waypoint with stop=true
has zero incoming/outgoing velocity, allowing a stationary shot without
spline overshoot. The 2031 samples at 35 Hz cover about 58 seconds: keyboard,
drive fronts, case corner, CRT, complete-machine reveal, then drone return.
The original +X drone nose follows its velocity; banking follows turn rate.
The drone crosses diagonally from lower-left to upper-right near the camera
on the swoosh, retaining forward clearance instead of aiming into the lens.

Synchronization uses MUSIC0 continuously, starting at order 18. music.py
reads its XOR-packed S3M patterns, including speed changes and pattern breaks.
The flyover starts at order 19. Its clock follows the actual DIS order/row,
interpolating with VGA retraces between rows. The swoosh is order 25 rows 6/8
(51.60/51.84 seconds after music start, 47.76/48.00 into the flight). The full
Robotron is fully visible by flight second 45.5, before the swoosh. The camera
holds still through second 49 and the drone continues straight out of view.
The overview occupies the original Future Crew logo interval. The final
frame survives loading CRED.EXE; CRED.SYN gates the first card at order 28,
row 0 (62.40 seconds after music start). Order/row numbers here are decimal.
FLIGHT.LOG and CRED.LOG record the runtime cue positions and are copied into
the capture directory. The loader normalizes each fread buffer so an animation
larger than 64 KB cannot wrap a far-pointer segment window.

The 21 cards restore the original illustrated-credit count and cadence:
102 entry retraces, 200 hold retraces, 59 exit retraces plus upload/loading.
Their nominal animation duration is about 108.5 seconds. Twenty-one distinct
views illustrate the technical pages, including crops of the CPU, RAM banks,
display memories, controllers and connectors. Captions, part selection, camera
angles and focus_chips/focus_parts/focus_component crop settings live
in assets/robotron/credits.json. Reference configuration details are labelled
as such, rather than asserted as verified properties of this specimen.
Images have black backgrounds and a thin white frame. Keyboard photographs
show only the populated narrow controller board; the display-board photograph
shows the component side. Generated SCAD wrappers and PNGs are in
build/robotron. Source provenance and licence notices remain in assets/robotron.

source_geometry.py freshly exports the fascia, drive fronts and case-base
front from the canonical model.scad. It preserves openings and recesses while
quantizing curves to 0.5 mm in X/Z and 0.1 mm in depth; hidden rear faces and
subpixel power-lens texture are simplified. The monitor has a physical 2 mm
horizontal housing joint. Cached source exports are invalidated by SCAD hashes.

build/robotron/report.json records source mesh and SCAD hashes, generated object slots,
instance count and flight settings. build/assets.json records installed DOS
file hashes. The host now propagates a failed Robotron flyover as an error;
run.py also preserves DOS stdout in capture/<timestamp>/demo.log.

Run all conversion/animation tests in the optional environment:

    RT1715/build/host-python/bin/python -m unittest discover -s RT1715 -v

Make a shareable, aspect-correct MP4 after a completed capture:

    python3 RT1715/preview.py RT1715/capture/<timestamp>

This requires ffmpeg and writes build/robotron-preview.mp4 by default. It
joins display-mode segments and uses the continuous captured WAV audio.

Validation includes a complete headless playback, all 21 credit cards,
non-silent audio and runtime music-cue checks. The runner requires the overview
at order 24 before the order-25 swoosh, and credits at order 28 row 0.
Headless normal exit, termination, one-second timeout and Ctrl-C cancellation
were checked; none needs a quit confirmation. Run results and cue logs are
saved alongside each capture. The original illustrated cut's captured WAV
is 174.973 seconds (capture/20261014-110531-710934).

Latest validation: capture/20261014-170328-690943, 29 host tests passing,
21 cards complete, 174.944 seconds captured audio and 175.51 seconds wall time.
Overview 24:56 precedes swoosh 25:8; credits start at 28:0 and end at 43:29.
Reviewed captured keyboard/drive occlusion, monitor joint and wide-before-pass
sequence. All 21 rendered image hashes are distinct; current SCAD hashes match.

Keyboard rendering follow-up: the supporting shell/deck tops are divided into
20 mm panels so one large polygon cannot overwrite an entire bank of keys.
The globally sorted draw pass transforms only each flat-shaded face's vertices
and normal in a contiguous batch, avoiding repeated whole-object transforms.
Fully offscreen faces are rejected before sorting; the shell has an opening
under the deck, so hidden overlapping keyboard skins are not drawn. Gouraud objects retain
the full transform path. The loader uses DOS UMB-first allocation when available
and restores the previous DOS allocation strategy/link state before returning;
DOSBox-X's existing umb=true supplies the extra scene memory.
CPU and CRT-controller cards show their complete boards with the relevant IC
highlighted in amber. The floppy-controller view includes surrounding circuitry.
The current local model identifies the 32 RAM packages as M4164B-12; the cards
follow that corrected source label. These local source updates are consumed
read-only and recorded by content hashes, including uncommitted model updates.

Performance comparison against capture/20261014-170328-690943: RGB frame
hashes over the first 50 seconds show 1019 image changes versus 848 (+20%).
The first 20 seconds, containing the keyboard sweep, improve from 208 to 268
(+29%). These count visible frame updates, not VGA refreshes or a fixed FPS
guarantee. Detailed near views remain more expensive than the wide overview.

Keyboard/diagonal-pass validation: capture/20261014-172653-440061, all 31
host tests pass and all 21 cards complete. Captured audio is 174.930 seconds;
wall time is 176.99 seconds. Overview 24:56, swoosh 25:7, credits 28:0–43:29.
Headless playback exits normally with no confirmation. Reviewed keyboard
closeups/pullback, the diagonal pass and the revised board-context images.

Polish pass: each key mesh now starts with a six-face, eight-vertex coarse cap.
At camera depths beyond 240 mm, painter.c transforms only that envelope and
its six normals; nearer keys use the dished cap and full legends. Both levels
retain the same overall envelope and bounds. This avoids drawing unreadable distant
legends while preserving detailed keys in the foreground.

Eight technical cards have labels and leader lines rendered at the actual
160x100 DOS image resolution. Separate colour-mask renders identify the visible
source component positions using the identical camera and geometry; RAM groups
use corner brackets. Labels are configured by view.annotation in credits.json.
The black background and white picture border remain.

Case, drive-recess and blue-key palette ramps have brighter ambient shades,
retaining the dark seams and original drone/music palette entries. The diagonal
exit now accelerates along its existing line, with its timed position unchanged
at flight second 47.76. The overview still precedes the pass; credits retain the
original card count and retrace cadence.
The earlier painter implementation cached transforms for consecutive face
groups. The current depth renderer transforms each visible object only once.

Polish validation: capture/20261014-174534-351043, 33 host tests pass;
all 21 cards complete, audio 174.930 seconds, wall time 177.11 seconds.
Overview 24:55, swoosh 25:7, credits 28:0–43:29. Compared with the preceding
capture/20261014-172653-440061, the first 20 seconds contain 350 visible image
updates versus 268 (+31%); the first 50 contain 1215 versus 1019 (+19%).
These are RGB frame-change counts, not refresh-rate guarantees. All 96 key
meshes satisfy the native eight-vertex/six-normal coarse-layout contract.
The original drone mesh and protected palette ranges remain byte-identical.

Depth and presentation pass
---------------------------
The camera briefly holds keyboard and drive details, rounds the drive-to-CRT
turn, and pulls back gradually before the original timed overview and swoosh.
Near keycaps have chamfered corners and dishes; distant keys retain the coarse
six-face envelope. The CRT uses a finer 12 by 10 grid, drive latch curves retain
more source detail, and keyboard side boundaries match the deck subdivisions.

Annotated credit close-ups now include a full-board locator inset with an
amber rectangle showing the featured component group. Both images come from
the same source model and camera. Set view.locator=false to omit the inset.
The music, 21-card cadence, black backgrounds and white borders are preserved.

Build, play headlessly, validate music cues, and export review artifacts:

    RT1715/build/host-python/bin/python RT1715/build.py --robotron --review

A normal python3 RT1715/run.py also exports the review after successful Robotron
playback. Use --no-review during quick iterations. Export an existing capture:

    RT1715/build/host-python/bin/python RT1715/review.py RT1715/capture/<timestamp>

ffmpeg and Pillow are required for review export. Outputs include the complete
build/robotron-preview.mp4, a labelled build/robotron-review.mp4 excerpt reel,
and build/robotron-review.png contact sheet. Each capture retains its own reel,
contact sheet and review.json with shot timings and playback validation.
The sheet samples keyboard, drives, CRT, reveal, flyby and technical cards;
inspect the video as well, since a still cannot establish motion quality.

Depth/presentation validation: capture/20261014-182143-295674; 38 host tests
pass. All 21 cards completed headlessly, with normal exit and no confirmation.
Wall time 175.65 seconds; captured audio 175.358 seconds (startup capture length
varies). Overview 24:55, swoosh 25:6, credits 28:0–43:29. Source SCAD hashes and
built asset hashes match; the drone mesh and protected palette are unchanged.
Keyboard, drive fronts, CRT seams, reveal and diagonal flyby were inspected.
The final 29-second review reel and contact sheet were exported successfully.

Depth testing trades speed for correct per-pixel visibility: this capture has
184 visible image updates in its first 20 seconds versus 350 for the preceding
painter build. Camera holds and the adaptive CPU budget also affect this count;
it is not a fixed frame-rate guarantee. Music-position timing remains intact.

Assembly kernels
----------------
fast.asm contains five real-mode 386 routines, host-assembled with JWasm:
- rt_span386: depth-tested VGA plane spans with shading interpolation and a
  saturating decal bias. Interpolants and addresses remain in registers.
- rt_edges386: initializes scanline bounds and walks all three triangle edges
  inside one assembly call, including signed fixed-point slope calculation.
- rt_muldiv: signed IMUL/IDIV with a 64-bit intermediate product, a nonzero
  divisor and a result constrained to signed 32 bits by the renderer.
- rt_clear386: REP STOSD plus byte tails, used to clear EMS depth pages.
- rt_copy386: REP MOVSD plus byte tails, used for animation buffer compaction.
  It supports disjoint buffers or forward overlap (destination before source).

fast.h explicitly declares far stack-cdecl functions; long results return in
DX:AX. This avoids mixing Watcom's register convention with the original C ABI.
All far buffers must remain within their 64 KB segment windows. The original
library's memcpy/memmove already use REP MOVSW and its fills use REP STOSW;
small ordinary copies retain those routines. The generated U2E.MAP and FAST.LST
make the native symbols and emitted instructions inspectable.

C retains scene management, clipping and scanline setup. Fully onscreen faces
bypass clipping, and flat lighting is evaluated once per face. Host tests keep
an independent portable arithmetic/span path. Run the actual assembly tests:

    RT1715/build/host-python/bin/python RT1715/verify_native.py

This host-builds fast_test.c and runs it in an isolated headless DOSBox-X with
fixed 300000 cycles. It checks 2000 signed arithmetic vectors, 200 span cases
(including rejected pixels, shading slopes, decal saturation and EMS-page-edge
addresses), 400 triangle edge cases, and buffer alignment, odd tails, guard
bytes and forward overlap.
Results and a kernel benchmark are saved in build/native-tests/result.json.
The span benchmark processes 10.24 million pixels; timings are emulator-specific.
Bulk operations can fall below the DOS clock resolution; zero ticks do not
establish a throughput improvement. Full-demo captures remain the final check.

Assembly validation: capture/20261014-184149-318314, all 38 host tests and the
native kernel suite pass. The complete headless run exits normally after all
21 cards; wall time 175.89 seconds, captured audio 175.358 seconds. Overview
24:54, swoosh 25:6, credits 28:0–43:29. No confirmation dialogs. Source and
built asset hashes match; the original drone mesh and palette are preserved.

At fixed 300000 cycles, the native span benchmark measured 2197 ms for C and
549 ms for assembly (~4x); edge processing measured 604 vs 385 ms (~1.6x).
Against capture/20261014-182143-295674 under the same adaptive CPU setting,
visible RGB frame updates increased from 184 to 219 in the first 20 seconds
(+19%), and 941 to 1006 in the first 50 seconds (+7%). These full-scene counts
include holds and depend on host load; kernel speedups do not imply the same
whole-demo speedup. The final preview, review reel and contact sheet were
regenerated and the keyboard, drive fronts, CRT and diagonal pass inspected.

Span and lighting follow-up
--------------------------
Constant-color spans now use a dedicated assembly loop that skips Gouraud
interpolation. The C setup stores triangle-invariant span parameters once and
avoids EMS page lookups for empty spans. Gouraud lighting is cached by normal,
shading mode and transformed object; generation wrap clears the cache safely.

Two scanline batching designs were tested and discarded: buffering overhead
removed the expected gain. The retained renderer calls the span kernel directly.
At fixed 300000 cycles, native lighting measured 605 ms direct versus 274 ms
cached for repeated shared normals. Constant-color spans measured 440 ms versus
494 ms for interpolated spans. These are kernel timings, not whole-demo gains.
The suite additionally checks 6000 lighting cases, repeated cache hits, shading
mode changes and generation wrap; all 38 host tests also pass.

For comparable full-demo captures, pin the emulated CPU budget:

    python3 RT1715/run.py --cycles 300000
    python3 RT1715/compare_runs.py BASE_CAPTURE CANDIDATE_CAPTURE --output comparison.json

Playback records the actual DOSBox CPU setting, renderer hash and scene hash.
The comparison rejects mismatched CPU settings or available scene hashes and
counts visible RGB changes in the first 20 and 50 seconds. These include camera
holds and are not refresh rates. Older captures lacking scene hashes report a
null scene match; their assets must be checked separately.

Follow-up validation: capture/20261014-190652-233308 passes full headless playback
and all 21 credit cards, with no confirmation dialogs. Fixed 300000 cycles:
188 versus 181 visible updates in the first 20 seconds (+3.87%), and 949 versus
919 in the first 50 seconds (+3.26%), against capture/20261014-185327-420598.
This is a single-run comparison, not a statistical performance guarantee.
The compact batching experiment reached only 184/940 updates and was removed.
Wall time was 176.68 seconds; captured audio 174.930 seconds. Overview 24:54,
swoosh 25:6, flight end 26:57 and credits 28:0–43:29 satisfy the synchronization
checks. The review contact sheet was inspected and preview/reel regenerated.
All 22 source SCAD hashes match current files; built asset hashes, original
drone and protected palette remain valid. Scene assets were unchanged across
these runs; the baseline predates automatic scene-hash capture metadata.

Protected-mode renderer
-----------------------
The Robotron flyover now uses Open Watcom's native host wcc386 compiler and an
embedded DOS/32A extender. It is still a DOS executable. The resident DIS/STMIK
music player and the credits remain in their existing real-mode implementations.
Tested configuration: DOSBox-X dynamic core, 486 CPU, 32 MB RAM, headless SDL.

The 128 KB depth buffer is contiguous extended memory. Rendering performs no
EMS mappings or DPMI calls. Four planar RAM color buffers are uploaded with
REP MOVSD once per frame, requiring only four VGA plane selections. The direct
VGA alternative remains available for comparison. EMS remains enabled for the
original music subsystem; removing it from the renderer does not remove that
separate dependency.

Vertices are projected once into full-width coordinates, clipping flags and
reciprocal depth. Scanline row origins advance by addition; horizontal offsets
still follow each edge. Flat and Gouraud pixel kernels retain depth testing and
the saturating key-legend decal bias. Shared-normal lighting remains cached.
Original mesh records explicitly retain their 16-bit fields under the 32-bit
compiler. The full animation stream is loaded into RAM before playback.

The original private EXE loader copied the parent's executable path into the
child PSP environment, which prevented a DOS extender from reopening its own
file. The Robotron flyover now uses DOS EXEC. A new DIS service 11 snapshots
tracker order/row and a monotonic retrace counter atomically. The protected
renderer queries it at frame boundaries through DPMI; no real-mode interrupt
callback points into protected code. The scheduler holds when rendering is
faster than the original 35 Hz animation and skips poses when it is slower.
Music continues uninterrupted, and the overview remains on screen for credits.

Host toolchain setup (no compiler runs inside DOS):

    python3 RT1715/setup_pm.py
    RT1715/build/host-python/bin/python RT1715/build.py --robotron

setup_pm.py extracts the official Open Watcom 2026-11-01-Build snapshot locally into
build/toolchain/watcom. Verified archive SHA-256:
89e90b7544cf3ea4a38124ec4c104a5027f31101405d7115c3f833daa465bb48
The dated download is cached under ${XDG_CACHE_HOME:-$HOME/.cache}/open-watcom.
Use --archive /path/to/ow-snapshot.tar.xz to supply the tested archive, or set
WATCOM32 to an existing native distribution containing wcc386, h/, lib386/ and
binw/dos32a.exe. No sibling checkout is modified. Toolchain hashes are written
to build/renderer32/toolchain.json. Upstream tools and DOS/32A licensing:
https://github.com/open-watcom/open-watcom-v2
https://github.com/open-watcom/open-watcom-v2/tree/master/contrib/extender/dos32a

Rebuild only the renderer and launcher against existing prepared assets:

    python3 RT1715/pm_renderer.py

A full Robotron build defaults to --renderer protected. --renderer real retains
the previous 16-bit renderer for regression comparisons. The original city and
example-project builds retain their existing renderer behavior.

Validation and comparison:

    python3 RT1715/verify_pm.py
    RT1715/build/host-python/bin/python -m unittest discover -s RT1715 -q
    python3 RT1715/run.py --cycles 300000 --color ram
    python3 RT1715/run.py --cycles 300000 --color direct --no-review
    python3 RT1715/compare_runs.py BASE_CAPTURE CANDIDATE_CAPTURE

--dos-dir selects an isolated complete runtime directory for archived baselines.
run.py normalizes DOSBox's child-process capture filenames into chronological
segments before exporting previews. Runtime metadata records the renderer mode,
color backend, source-scene and executable hashes, CPU setting, music cues and
frame/vertex/triangle/span/clipping counters. Counters are not refresh FPS.

The protected-mode native suite checks 2000 signed multiply/divides, 2000 wide
dot products, 800 spans, 128 matrix/normal cases, full-width projection, 258
uploads with guards and byte tails, and 160 complete clipped raster images
against the scalar host backend. The 38 host tests and the legacy native kernel
suite also pass. The native raster comparison covers flat/smooth interpolation,
decals, viewport clipping and unchanged pixels outside the letterbox.

Protected-mode validation (fixed 300000 cycles, unchanged scene assets):

  Renderer                  First 20s updates   First 50s updates
  Legacy, run 1                       188                 949
  Legacy, repeat                      188                 949
  Protected RAM, run 1                353                1355
  Protected RAM, repeat               353                1355
  Protected direct VGA                343                1345

The repeated RAM result is +87.77% / +42.78% versus legacy. Direct VGA is
slightly slower on this DOSBox-X configuration, so RAM is the default. These
are visible RGB frame-change counts, not monitor refresh FPS or a guarantee
of the same speedup on physical hardware. No simultaneous full-demo benchmarks
were run. The completed protected flight renders 1806 frames; counters confirm
zero renderer EMS mappings. Its data segment was observed above 1 MB.

Final capture: capture/20261014-193700-188192. All 21 credits complete with a
normal DOS exit and no confirmation dialog. Wall time 175.18 seconds, captured
audio 174.930 seconds. Overview 24:54, swoosh 25:6, flight end 26:57, credits
28:0–43:29. The first RAM and direct-VGA captures pass the same cue checks.
The final preview, review reel and contact sheet were regenerated. Keyboard,
drive fronts, monitor joint, full reveal, diagonal flyby and technical credit
images were inspected. Original drone, protected palette and MUSIC0 are intact.

Detailed measurements and toolchain hashes are recorded in
benchmarks/protected-mode.json. Scene geometry was held fixed throughout these
renderer comparisons. The sibling 3d-models checkout received concurrent edits
to the interior/PCB sources during validation; those in-progress edits were not
imported into this renderer upgrade. A later full --robotron build will prepare
assets from the then-current source models.

Uncapped renderer benchmark and subsequent kernels
-------------------------------------------------
Measure actual rendering cost independently of music/retrace pacing:

    python3 RT1715/benchmark.py --label candidate
    python3 RT1715/benchmark.py --label repeat --reference PATH/result.json

Each run copies the current U2E runtime into build/pose-benchmarks, decodes six
fixed camera poses, then times 120 renders per pose, including VGA uploads.
Asset loading, animation decoding, warm-up and color hashing are untimed.
Counters include the warm-up (121 renders); timings include only 120 renders.
The DOS clock advances in roughly 55 ms steps, so small differences should not
be treated as precise. References must use identical scene assets and CPU
settings; the tool rejects any changed pose image checksum. Run performance
measurements sequentially. No music player is needed for this benchmark.

Implemented in measured order: benchmark, whole-triangle assembly traversal,
conservative object bounds rejection, fused assembly transform/projection.
The triangle kernel keeps edge walks, row setup, VGA planes and pixels in one
assembly call. Bounds include all original vertices and use wide intermediate
arithmetic plus a pixel margin. Near-plane clipping remains in the raster path.
The fused loop retains camera-space coordinates for clipping/backface tests,
full-width projection, signed matrix truncation and 64-bit dot products.
Normal rotation now happens only after an object passes projection rejection.
The original scalar stages remain available to native verification.

Fixed 300000 cycles, milliseconds per render (same six image hashes):

  Pose          Baseline   Triangles    +Bounds     +Fused
   420            41.650      29.300     28.842     27.467
   980            27.008      19.683     19.683     18.308
  1840            18.308      14.650     14.192     13.733
  2660            10.075       7.325      6.408      6.408
  3200            18.767      16.933     17.392     16.475
  3750            18.308      16.475     16.933     16.017

Final reduction: 12–36% per pose versus the starting protected renderer.
Bounds help close passes most; their small overhead remains in the overview.
These are emulator measurements, not promised physical-hardware speedups.
Detailed stage hashes, counters and measurements: benchmarks/renderer-kernels.json.
Native verification additionally compares 40000 randomized fused vertices with
the separate transform/project pipeline and checks 2000 conservative bounds.
Prepared model assets are unchanged by this optimization.

Full playback validation: capture/20261014-204840-907867, fixed 300000 cycles.
1902 rendered flight frames; visible RGB updates rise from 353 to 448 in the
first 20 seconds (+26.91%) and 1355 to 1452 in the first 50 seconds (+7.16%).
All 21 credit cards complete, with normal DOS exit and no confirmation dialog.
Overview 24:54, swoosh 25:6, flight end 26:57, credits 28:0–43:29 are unchanged.
Original drone, protected palette entries and complete MUSIC0 payload match.
The preview/review artifacts were regenerated and visually checked. Both native
kernel suites and all 38 host tests pass.

Viewport traffic and triangle setup follow-up
--------------------------------------------
The flyover clears and uploads only rows 25..174 after page initialization.
That cuts routine depth clearing, color clearing and VGA upload bytes by 25%.
RAM borders and all four VGA pages are initialized explicitly; changing the
viewport invalidates their cached borders. Direct VGA retains the same rules.
Objects rejected by bounds now leave the pipeline before distance calculation
and sorting. Gradient divisions and row origins run inside the triangle
assembly call, with exact signed rounding and 64-bit scaled numerators.

Two additional experiments were implemented and measured: spatial keyboard
batches and depth storage in VGA-plane order. Keyboard grouping showed no
clear gain at the timer's resolution, so the additional grouping code was not
retained. Planar depth passed the raster checks but was not retained: its
mixed timing changes did not establish an overall improvement in DOSBox-X.
These experiments do not establish performance on a physical CPU/cache.

For repeatable comparisons, benchmark.py now accepts --samples and --dos-dir:

    python3 RT1715/benchmark.py --label repeat --samples 5
    python3 RT1715/benchmark.py --label old --samples 5 --dos-dir ARCHIVED_RUNTIME

Each sample launches the same isolated runtime; timings/counters are summed
and raw per-sample tick measurements are preserved. Reference comparisons
normalize for sample count. Five samples give 600 timed renders per pose,
plus five untimed warm-ups. Repetition checks repeatability, but the roughly
55 ms clock quantization still limits small per-pose speed claims.

The native suite now exercises all four VGA pages, repeated clears, changing
viewports, RAM/direct rendering and eight complete direct-VGA raster images.
It compares both the C and assembly triangle paths on 160 complete images,
including full-range reciprocal depth. The original scene image checksums
remain unchanged. Stage measurements: benchmarks/renderer-followup.json.

Five-sample comparison at fixed 300000 cycles (milliseconds per render):

  Pose          Starting renderer     Retained final
   420                     27.463             27.467
   980                     18.308             18.308
  1840                     13.732             13.272
  2660                      6.408              5.952
  3200                     16.477             16.020
  3750                     16.018             16.018

Three views improve by about 3–7%; the other three are effectively unchanged.
Total measured time over these equally repeated poses decreases about 1.4%.
This is a modest follow-up gain, separate from the earlier renderer upgrade.
Both baseline and final runs use identical assets and produce the same six
image checksums, triangle counts and span counts. The planar-depth experiment
was about 0.5% slower in aggregate than the retained version; neither that
small difference nor timer-quantized ties justify keeping the layout change.

Completed playback: capture/20261014-213333-188258, fixed 300000 cycles.
All 21 cards and music cues pass, with normal exit and no confirmation dialog.
Overview 24:54, swoosh 25:6, flight end 26:57, credits 28:0–43:29 are unchanged.
1904 flight frames render; visible updates are 451/1454 in the first 20/50s,
versus 448/1452 before this follow-up. Both native suites and all 38 host tests
pass. The regenerated contact sheet and flyby strip were visually reviewed.
Original drone, protected palette entries and MUSIC0 payload are byte-exact.

Presentation pass: motion, materials, credits and asset editing
--------------------------------------------------------------
The presentation now has one validated entry point:
assets/robotron/presentation.json. See assets/robotron/EDITING.txt for model,
photo, SCAD-render, ASCII-text, material and motion replacement instructions.

Camera holds let key legends, drive mouths and the monitor seam register.
The drone retains its exact tangent-facing nose and musical flyby anchors;
continuous-acceleration motion and smoothed, restrained banking refine its turns.
Robotron palette ramps distinguish paint, metal and recesses. Curved CRT glass
uses smooth normals, a glow floor and a broad view-dependent sheen. Its geometry
and shared bezel boundary remain unchanged, and drone palette slots are protected.

The 21 technical cards now introduce the workstation, then explain individual
components with shorter, hierarchical captions and specific annotated views.
Focused cards carry board/part locators. The controller keyboard PCB remains the
narrow assembly. Reference configuration facts remain labelled as references.
The latest source snapshot and per-input hashes are kept locally for provenance.

The final overview fades into black before the first card. Card entrances now
follow authored tracker beats, with eased movement and palette fades. Live cue
scheduling preserves the 28:0 start and original 43:29 end instead of accumulating
fixed-frame holds. Generic editable projects without CRED.CUE retain their old
transition behavior. Playback validates all scheduled card entries automatically.

Validated with 43 host tests, both native renderer suites and full headless
DOSBox-X playback at fixed 300000 cycles (capture/20261014-220008-548049).
All 21 entrances land on their scheduled tracker rows with zero measured cue
error; overview 24:54, swoosh 25:6 and credits 28:0-43:29 remain intact.
Playback exits normally without confirmation. Original drone data, protected
palette slots and music payload remain byte-exact. The final review contact
sheet was visually inspected. Results: benchmarks/presentation.json.

Later software-rendering techniques
----------------------------------
See OPTIMIZATIONS.txt for design, sources, PM.OPT switches and reproduction.
The host now bakes conservative visibility and stable draw order for every
encoded animation pose into U2E.VIS. DOS validates source fingerprints and falls
back to live selection when the cache is stale or absent. Optional files are
checked through DOS attributes before opening to avoid the resident loader's
fatal missing-file lookup. Identical local
transforms also share their camera composition within a frame.

The retained default is about 3.3% faster in aggregate than live selection in
the same executable, and about 2.4% faster than the starting renderer. This is
an equally weighted six-pose comparison, not an end-to-end demo FPS claim.
Five-sample cached/live timings at fixed 300000 DOSBox-X cycles (ms/render):

  Pose          Live bounds/sort        Cached draw list
   420                    27.463                  27.005
   980                    18.765                  18.308
  1840                    14.188                  14.188
  2660                     4.120                   4.120
  3200                    16.478                  15.103
  3750                    16.020                  15.103

The single-sample fixed-100000 comparison improves about 2.1% in aggregate
against the starting renderer, with identical six-pose images. Small timing
changes remain limited by the roughly 55 ms DOS timer granularity.

Screen-space keyboard LOD with hysteresis is available as a quality option.
Coarse 8x8 occlusion, 16-row raster tiles and deferred visible-span shading were
implemented and measured, but cost more than they save on this scene. They
remain disabled by default, with buffers allocated only when selected.
Diagnostic stage timers and exact pixel-test/pass counters support further
experiments; instrumented timings are not comparable to the assembly fast path.

All 2,031 cached draw lists match live DOS culling/sorting. Occlusion, tiling and
deferred shading each produce the same 2,031 frame hashes as the default path.
49 host tests pass, including queue overflow, mixed layers and all experiment
combinations. Both native suites and the legacy renderer host build pass.
Full measurements, renderer/scene hashes and audit digests are recorded in
benchmarks/later-techniques.json.

Full headless playback passes at fixed 300000 and 100000 cycles, with normal
DOS exit and no confirmation dialog. Captures: 20261015-115315-974546 and
20261015-115617-996382. All 21 card entries have zero measured tracker-row
error in both runs. The swoosh remains 25:6 and credits remain 28:0-43:29.
At 300000 cycles, overview/end remain 24:54/26:57 and 1905 flight frames render.
At 100000 cycles, overview/end are 24:55/26:58 (within cue tolerances); 1195
frames render as the player skips overdue poses to keep up with the music.
The normal-speed review contact sheet was visually inspected.


Continuous pursuit and rotating overview (2026-10-15)
---------------------------------------------------
The close camera route now uses continuous-acceleration quintic interpolation,
with the duplicate detail holds removed. Its target follows the drone at 55%
weight, smoothly releasing that influence from 30 to 36 seconds. The monitor
shot is a moving arc past the left cabinet corner and horizontal seam, with
more distance from the glass before the wide reveal.

After the unchanged diagonal swoosh, the camera stays fixed and the complete
workstation turns 90 degrees counterclockwise about world Z (viewed from above).
Every part, including each key, shares the pivot [0,-100,0] mm. The turn eases
in and out from 48.5 to 57.2 seconds, before the final fade; the drone is excluded.
The host regenerates animation and exact-pose draw lists for this moving scene.
No runtime renderer or music changes are needed.

All 52 host tests pass, including camera speed/acceleration continuity, rigid
rotation, and the fixed wide camera. The headless DOS route audit verifies all
2,031 draw lists against live culling/sorting. Drone transforms and visibility
are identical to the previous release at every pose; original music is byte-
identical. Playback evidence is in benchmarks/camera-motion.json. The review
reel/contact sheet now includes the beginning, middle and end of the turn.


Source-shaped keyboard (2026-10-15)
---------------------------------
The close flyover now uses source-sampled keycaps instead of generic tapered
cream/blue blocks. The converter combines the canonical shell/core/insert
exports, samples their exterior, keeps the stepped skirt and rounded body, and
projects both the shallow dish and legend ink onto the visible surface. Hidden
underside cavities are omitted; shared shapes are cached across legend variants.
Black keys carry pale legends, the CE key is red, and light function keys have
silver tops with blue-grey rims (an opaque approximation of the clear shell).
The existing inexpensive distant LOD and the original palette reservations stay
in place. All key mesh hashes and placements match the latest sibling manifest.

54 host tests pass, including silhouette checks at multiple heights and legend
surface clearance. Build/playback evidence is in benchmarks/source-keycaps.json.
At fixed 300000 DOSBox-X cycles the richer keys render 1,790 flight frames
(previously 1,925), about 31 fps averaged over the authored 58-second flight.
Full headless playback passes: overview 24:54, swoosh 25:6, flight end 26:57,
and credits 28:0 through 43:29; all 21 card entries retain zero cue error.


Anticipatory steering and the key-row opening (2026-10-15)
-------------------------------------------------------
The drone now points and banks toward the tangent 0.45 seconds ahead, instead
of waiting for its current velocity to turn. Anticipation fades from 42 to 45
seconds; the final diagonal swoosh remains unchanged. The first seven seconds
fly between keyboard rows at local Y=-25.5 mm, Z=9.8 mm, below the rounded caps.
The camera follows 35 mm behind, just above their tops. A miniature opening
scale (23%) provides wing-tip clearance; the original mesh smoothly returns to
full size during the climb from 8 to 16 seconds.

The protected-mode player's inherited white flash is replaced by black, keeping
all 100 pre-roll retraces and the original music gate. The opening changes no
reveal, swoosh, rotation or credits cues. 56 host tests cover anticipated heading,
wing-tip clearance through the channel and climb, camera continuity and the
unchanged swoosh behavior. Evidence is in benchmarks/key-channel.json.
Full headless playback at fixed 300000 cycles renders 1,828 flight frames;
reveal/swoosh/end stay at 24:54 / 25:6 / 26:57, and credits at 28:0-43:29.
All 21 credit entries have zero measured cue error. The opening black frame,
key channel, climb and subsequent review shots were inspected in the capture.


Key-channel readability and rounded distant keys (2026-10-15)
-----------------------------------------------------------
Black key plastic now uses a restricted charcoal range from the existing dark
palette ramp, revealing shoulders and dishes in the close channel. Other scene
materials keep their prior lighting. The original drone receives a small surface
highlight boost, strongest on oblique surfaces and clamped inside each original
material ramp. Its mesh, palette, scale and route are unchanged.

Distant caps now use source-sampled octagonal outlines: 14 faces and 16 vertices,
including flat tops instead of detailed dishes/ink. The generated key-r- name
selects this prefix in both DOS renderers; old key- objects remain compatible
with the original six-face/eight-vertex layout. Close source-derived caps remain
unchanged, apart from their charcoal shading. No extra instances are introduced.

57 host tests pass. Native lighting tests verify ramp limits and unchanged
unrelated materials; the native kernel suite passes. Full playback and route
validation evidence is recorded in benchmarks/readability.json.
At fixed 300000 DOSBox-X cycles the full run still renders 1,828 flight frames,
matching the preceding capture's count. Reveal/swoosh/end remain 24:54 / 25:6 /
26:57, credits remain 28:0-43:29, and all 21 entries have zero measured cue error.
The key channel, climb, overview and rotation were visually inspected.


Legend, climb and CRT polish (2026-10-15)
---------------------------------------
Key legends have slightly larger cells and 24% thicker one-cell strokes. Both
pale and dark ink receive the small decal depth offset; previously pale strokes
could lose pixels against the cap surface. The existing glyph shapes and source
legends are preserved, including symbols and two-line labels.

Camera waypoints at 10 and 14 seconds ease farther back during the climb and
keep the target higher. Peak pitch speed across 8..16 seconds drops from 4.16
to 2.76 degrees/second. The drone's route and all music anchors are unchanged.
CRT glass uses a broad quadratic reflection, spread over 16 closely spaced dark-green shades, instead
of a steep power-16 spot and a separate brightness threshold.

58 host tests and the native suite pass, including the climb pitch limit and
CRT reflection/cache checks. Normal/slow playback evidence and image cadence
measurements are recorded in benchmarks/polish.json.

Headless playback passes at 300000 and 100000 cycles, rendering 1,837 and 1,121
flight frames respectively. Normal reveal/swoosh/end: 24:54 / 25:6 / 26:57;
slow: 24:55 / 25:7 / 26:58 (within cue tolerances). Both credits runs retain
zero entry error on all 21 cards and finish at 43:29.

cadence.py measures repeated decoded images during seconds 8..46, excluding
intentional holds. Normal mean / p95 / longest holds are 33 / 57 / 86 ms;
slow holds are 49 / 128 / 157 ms, with 65 holds over 100 ms. The slower setting
is visibly less fluid, so 300000 remains the default. Encoded camera/LOD checks
find no rapid reversals within eight poses across the first 20 seconds.
The normal preview stays at build/robotron-preview.mp4; the slow comparison is
build/robotron-slow-preview.mp4. Reproduce cadence measurements with:
  python3 RT1715/cadence.py RT1715/capture/<completed-capture>

Front markings and climb framing
--------------------------------
The initial front_markings.py revision added geometric robotron 1715M lettering above the drives,
plus RESET / POWER / OFF / ON at the source model's control-label positions.
The model-name badge uses explicit 5x7 lettering raised 2 mm from the fascia
to avoid grazing-angle depth interference. It is a presentation addition; its typography and placement
were not claimed to be a traced historical logo. That initial badge is now
superseded by the photo-derived badge described under Finishing pass. The same lettering is included
in workstation credit renders. Runtime ink objects use the decal depth bias.

flight.json climb_framing coordinates camera distance with the miniature's
existing scale restoration. From 8 to 20 seconds the scale/distance ratio stays
within 15%; the correction fades out by 30 seconds. The drone path, steering,
key-channel clearance, final swoosh and music cues are unchanged. The first
credit camera now looks from the final turntable view's direction (inverse
90-degree assembly rotation), preserving the visible side of the workstation.

The common unclipped-polygon path feeds projected vertices directly to the
rasterizer. Six old-scene benchmark poses remain pixel-identical; measured
100000-cycle improvements are modest (approximately 0 to 2%). Hidden detailed
key undersides are also omitted: all 2031 camera poses stay at least 14.19 mm
above their bottom plane, and six reference images remain pixel-identical. This is not a
claim that slow-playback frame holds have been eliminated. See the latest
benchmarks/front-polish.json for final capture and validation evidence.

Monitor profile fidelity
------------------------
monitor_geometry.py replaces the rectangular CRT and sharp housing LOD with
source-derived profiles. The browser manifest's screen parameters drive the
258 x 211 mm superelliptic outline (power 4.5), ellipsoid radii 700/650/600 mm,
18 mm face depth and assembly position. Five radial rings / 32 perimeter
samples retain the bowed face within 0.119 mm of 48 sampled source-STL points.
Glass and dark gasket share their boundary; the tube has an opaque dark
backing. Guard shades keep fixed-point Gouraud interpolation within the green
CRT palette ramp instead of spilling into neighbouring beige paint colours.

The bezel now retains the source rolled profiles and recessed inner return;
its paint ramp is shaded down five steps to approximate the warm grey coating.
The housing has 10 mm rounded corners, a physical 2 mm mid-height joint, and
25 top vent marks at the source positions. Vents are inexpensive dark insets,
not fully modelled slots. The pedestal is an open tapered circular stand with
its separate dark base ring. Housing chunks stay within DOS object limits.

The canonical SCAD bezel/housing dimensions are mirrored in monitor_geometry.py;
only CRT profile parameters are read automatically from browser/model.json.
Update those profiles if the source enclosure changes. Source comparisons,
headless playback and timing evidence are in benchmarks/monitor-detail.json.

Animated disk loading and captured TOS/M startup
------------------------------------------------
flight.json's machine section controls the left drive (unit 0): insertion
24.0-26.0 s, lever closure 26.25-27.25 s, boot screens from 30 s and A> prompt
at 39 s. These times use the flight's 35 Hz music clock. Skipped render frames
advance the complete state; slower CPUs do not delay the sequence.

machine_actions.py preserves the source floppy jacket openings, medium and
label. The disk starts 90 mm withdrawn and disappears only after closure.
The source hub at Z=92 intersects the moving jacket's Z=89..90.3 plane. The
DOS adaptation raises the complete left lever 6 mm above its source pivot:
the 6.5 mm hub radius then clears the label by 1.2 mm. The handle starts
at 3 o'clock (+X), remains there until seating, and rotates 90 degrees
clockwise to 6 o'clock (-Z). At closure the seated disk is behind the lever in Y.
The right lever and sibling source repository remain unchanged. This small
mechanical adjustment is for animation clearance, not a measured correction
to the source computer. The drive LED follows captured FDC transfers on the shared boot clock.

assets/robotron/boot contains actual 640x288 framebuffer foreground masks
captured by booting DAC's S550 ROM and read-only TOS/M 1.0 image. The sequence
shows the SCP 3.0 loader, TOS/M system banner, automatic startup command and
final FKEY output with A> prompt. Glyphs and placement are captured pixels,
not replacement DOS fonts or invented messages. The final block cursor is
separated from its capture and blinked. Screens replace each other; pauses
are compressed to fit the existing music, not real-time boot emulation.
This represents the bundled DAC reference configuration, not a dump of the
physical specimen. Exact emulator/media identities and mask hashes are in
boot/provenance.json. No firmware or disk image is copied into this repo.

The full 80-column, 24-row display fits a 224x168 mm active area on the curved
CRT. A character cell is 2.8x7 mm, replacing the oversized 10.8x18.9 mm text.
Green phosphor uses palette entry 79; glass remains in 66..77 with dark guard
entry 78. Text, cursor, LED and lever poses follow the final assembly rotation.
Original camera/drone choreography, music and credit timing are unchanged.

To refresh the captured screens on the host (optional; normal builds use the
checked-in assets):
  RT1715/build/host-python/bin/python RT1715/capture_boot.py --dac ../dac
The tool checks DAC media/emulator hashes, mounts the disk read-only and runs
100 million emulated clocks using DAC's WASM core under Node. It modifies only
the requested output folder. See benchmarks/disk-boot-corrections.json for
clearance, capture reproducibility and DOS playback verification.

Finishing pass: readability, evidence, regression frames and distribution
----------------------------------------------------------------------
Credit audit: the two photographed drive assemblies are identified separately
as K5601 / Ratan, while TEAC identifies their controller boards. Memory uses
KiB; the reference disk has 80 cylinders and two sides. Existing reference
labels for clocks, matrix and media remain. See assets/robotron/SOURCES.txt.

Small-detail filtering: detail_aa.h retains Q4 projected positions for ink,
key legends and monitor vent marks. Sixteen fixed coverage samples per pixel are
composited after opaque depth, so fractional strokes blend instead of jumping
between whole pixels. Top-left edge ownership prevents double coverage at
shared edges. A host-generated RGB555 lookup chooses an existing palette entry;
no original drone palette entries are modified. Only touched pixels are reset
and resolved; ordinary polygons still use the assembly scanline renderer.
The extra buffers/table use 4,384,768 bytes of protected-mode memory. This is
selective coverage filtering, not full-scene anti-aliasing; details narrower
than the sample spacing can still alias. It trades some speed for stability.
The legacy/direct-VGA path remains unfiltered. U2E.AA enables the RAM path.

capture_boot.py now records drive A's FDC-transfer bit every 100,000 clocks.
The checked-in activity.json and framebuffer masks share one capture. The
flight.json machine.boot_clock maps their original clock positions to the
music: closure -> 0; loader -> 12M; OS -> 38M; startup -> 56M; prompt -> 100M.
The LED integrates transfers over each authored 1/35-second frame, preserving
short activity pulses without inventing periodic flicker. This retimes emulator
activity; it does not claim measured physical drive-lamp timing.

The badge is traced by trace_badge.py from owner photograph
PXL_20261013_113529099.jpg. White ink, glyph shapes, spacing and the location
below the left drive replace the earlier black 5x7 approximation above it.
The 82 x 4.6 mm footprint at X=-188.5, Z=49 is a photo estimate relative to
the drive front. badge.json records the photo hash, crop and straightening.
Flight uses thin quads; credit rendering uses closed solids of the same ink.
White ink uses the bright white palette entry to remain legible at VGA scale.

Visual checks are deterministic fixed-pose DOS renders plus the first full
credit card from a successful real playback. The normal check never updates
its baseline. --accept is an explicit baseline replacement after visual review:
  python3 RT1715/visual_regression.py --capture RT1715/capture/<run>
  python3 RT1715/visual_regression.py --capture RT1715/capture/<run> --accept
The /visual renderer mode consumes an ascending VISUAL.PTS list of even 70 Hz
frame indices and writes exact 320x200 PPMs. It does not invoke music or change
the shipped choreography. References cover keyboard, inserting/seated disk,
closed lever, loader/startup/prompt, swoosh, final view and credit handoff.
All image differences fail and produce diagnostic images; cue checks remain
separate so intentional-looking but mistimed frames cannot pass on images alone.

A validated runtime can be packaged without guest compilation:
  python3 RT1715/package_release.py --capture RT1715/capture/<run> \
    --visual RT1715/build/visual-regressions/<passing-run>
The ZIP contains only selected runtime assets, fixed tested DOSBox-X settings,
unattended launch scripts, user instructions, per-file SHA-256 checksums and
source/toolchain/validation provenance. Required attribution, component source
notices and toolchain licences accompany it. No historical firmware/disk image,
local debug settings or captures ship. A clean commit gives an unambiguous
release name; an uncommitted build is explicitly suffixed -work. The packager
rejects assets changed since validation. Extract and run the archive in an
isolated directory to verify the actual distribution before sharing it.

Smoother playback and monitor/keyboard corrections
--------------------------------------------------
The default headless DOSBox-X and packaged profiles now use fixed 600000 CPU
cycles with the existing 32 MiB RAM. Override with run.py --cycles when comparing
slower machines. The authored route remains 35 Hz; music and action timing are
unchanged. This profile uses a stronger emulated CPU, not a new DOS platform.

Detail filtering uses a 4x4 coverage grid instead of 2x2. Depth is evaluated
once per covered triangle/pixel, at the same pixel centre as opaque geometry,
then shared by its coverage samples. This removes repeated depth divisions
and avoids false occlusion from comparing different points on sloping keys.
Coverage edge equations advance by additions across the sample grid instead
of repeating three cross-product calculations at every sample.
Quarter-pixel strokes retain their energy across all 16 Q4 horizontal phases.
Sub-quarter-pixel details remain limited by sampling and the 256-colour palette.

CRT glass uses a darker green material; the two brightest reserved CRT entries
provide medium and bright green phosphor for filtered boot text. Historical
captured glyphs are unchanged. The front CRT gasket is reduced from 8 mm to
0.5 mm per side and the bezel return meets its new edge. The horizontal housing
joint remains present. See benchmarks/smoothing.json for measured cadence and
headless validation results.

Final measured close-pass cadence (8..46 seconds): mean image hold 32.39 ms
(previous 35.85), p95 42.80 ms (previous 71.34), maximum 85.61 ms (previous
99.88). Full flight rendered 1868 frames versus 1573. Full headless playback,
music/credit synchronization, 76 host tests, protected-mode kernel tests and
reviewed visual regression frames pass. The 1000000-cycle trial exceeded this
host's real-time capacity and was rejected in favour of 600000 cycles.

Bezel join and key-legend dropout correction
-------------------------------------------
The thin glass gasket was not the remaining outer gap. The bezel's rear outer
rim at Y=-145 was open in front of the housing at Y=-142. A triangulated collar
now joins their differently sampled rings with outward winding. The bezel's
only remaining boundaries are its CRT opening and shared housing interface.
The horizontal split in the monitor housing is intentionally retained.

Key lettering used Q4 projected coordinates over whole-pixel opaque geometry.
Evaluating both depth planes at the pixel centre did not compensate for the
opaque vertices' rounding. Filtered decals now use a slope-scaled depth offset
covering one pixel of displacement in both axes, plus two depth units. Actual
foreground surfaces still occlude them. Key ink also uses constant material
colour instead of per-triangle lighting, and fades from full opacity at 160 mm
to zero at the 240 mm geometry cutoff. This avoids sudden legend removal by
key LOD. Per-sample opacity adds 1,024,000 bytes to the detail buffers.

The regression suite includes consecutive close-key poses 650/660/670/680,
where the old renderer repeatedly lost entire letters. Host tests cover all
16 fractional-pixel phases on six depth slopes, opaque foreground occlusion,
partial opacity and the closed bezel return. Full motion checks use headless
DOSBox-X. See benchmarks/bezel-ink.json for validation and before/after frames.
Validation: 79 host tests, protected-mode tests, 14 visual reference images and
full headless playback pass. Mean close-pass image hold is 32.61 ms (about
30.7 FPS), p95 57.07 ms and maximum 71.34 ms, with no holds above 100 ms.
Music cues and all 21 credit-card transitions remain synchronized.

Presentation polish and continuous motion checks
------------------------------------------------
The monitor bezel now uses angle-weighted shared vertex normals and smooth shading with
palette guard shades. Its closed outer collar and the horizontal case split
remain intact. The CRT ramps from its dark glass floor to its normal sheen
from 31.4 to 32.1 seconds; captured loader text fades up over 31.6..32.3 seconds.
The existing captured block cursor continues its one-second blink cycle. These
small ramps are authored in painter.c at 70 Hz; boot masks and OS text do not
change. Moving the loader cue in flight.json requires retiming these ramps.

Credits keep their 21 images, technical facts and tracker schedule. Names use
the largest bright text, specifications a smaller bright line, and supporting
notes a smaller grey line. A short separator and consistent vertical spacing
make those levels easier to distinguish. The first CPU heading now explicitly
names the main processor.

Disk motion retains the 24..26 second insertion and 26.25..27.25 lever interval.
It advances to 94 percent by 25.55 seconds, pauses for alignment until 25.70,
then seats the last 5.4 mm by 26.0. The open lever gets a further 0.10 second
settling pause before its existing clockwise quarter turn. There is no reverse
travel or lever overshoot. The boot clock and music cues remain unchanged.

motion_regression.py exports every authored frame of the keyboard pass
(0..24 s), drive action (24..28 s), monitor approach (29..45 s), and swoosh
(46..49.29 s). /visual accepts up to 2048 ascending poses. Each run writes
35 FPS films, contact sheets and per-frame hashes in build/motion-regressions.
Completed PPMs are streamed into a CRC-verified frames.zip during capture;
films and contact sheets read the archive, and acceptance verifies every
frame hash directly from it. A run needs at least 128 MiB free. This avoids
accumulating hundreds of MiB of temporary frames during a review.
Normal runs fail on missing/changed references; they never accept them silently:
  python3 RT1715/motion_regression.py
After reviewing the films and sheets, explicitly accept the archived run:
  python3 RT1715/motion_regression.py --accept-from RT1715/build/motion-regressions/<run>
Acceptance verifies complete coverage, every exported frame and current asset
hashes. Continuous checks complement the fixed-pose and music/credit tests;
they do not claim that pixel hashes alone prove subjective motion quality.
Validation: 82 host tests and both native DOS kernel suites pass. The reviewed
motion baseline contains 1657 frames; stale-runtime and single-pixel corruption
controls are rejected, including an altered frame inside a valid ZIP. All 14
fixed visual references pass. Final full headless playback keeps every music
cue and 21-card transition. Close-pass cadence remains 32.61 ms mean (30.7 FPS),
57.07 ms p95 and 71.34 ms maximum, matching the preceding build. Evidence is in
benchmarks/presentation-polish.json. Temporary frame archives also prevent review exports
from filling the host disk during subsequent AVI capture.

Matched drive levers and final screen return (2026-10-15)
------------------------------------------------------
Both drive levers now use the same source-mesh fit, rather than lifting only
one by 6 mm. Scaling each lever uniformly to 80 percent around its own pivot
and setting both pivots to Z=96 mm gives a 24 mm grip and 5.2 mm hub radius.
The open hub bottom is Z=90.8, clearing the disk label at Z=90.301 by 0.499 mm;
the top stays below the drive front's Z=102 and the grip stays within its side.
This is a demo-side mechanical fit of the source approximation, not a new
measurement of the real mechanism. The left lever still opens at 3 o'clock,
seats the disk fully, then turns clockwise to 6 o'clock. The right stays open.

The overview stays wide through the swoosh and until 48.5 seconds. From then
to 57.2 seconds the camera eases toward the CRT while following the rigid
machine turn, ending with a front view of the captured OS prompt. Quintic
position blending gives zero endpoint velocity and acceleration; the machine's
90-degree Z rotation, soundtrack cues and credit duration remain unchanged.
Continuous visual coverage now includes the final screen return through 58 s.

Speed reference: 600000 fixed DOSBox-X cycles with the dynamic 486 core gives
about 31 FPS in the close pass. The DOSBox-X guide estimates 23880 cycles for
a 486DX2-66. Linear extrapolation is about 25 times that budget, or a purely
hypothetical 1.66 GHz 486; it is NOT a real-hardware requirement or benchmark.
DOSBox-X is not cycle accurate and instruction mix changes the comparison.
https://dosbox-x.com/wiki/Guide%3ACPU-settings-in-DOSBox%E2%80%90X
Validation: 85 host tests pass; the reviewed continuous reference contains
1963 frames and all 14 fixed visual comparisons pass. Full headless playback
20261015-223541-452093 passes all music cues and 21 credit transitions. Close
flyover cadence remains 32.61 ms mean (30.7 FPS), 57.07 ms p95, 71.34 ms maximum,
with no holds above 100 ms. See benchmarks/lever-screen-return.json.

Substantial renderer optimizations (2026-10-15)
---------------------------------------------
The host now prefilters lettering coverage, determines contributing faces, and
bakes projected/shaded polygons for all 2031 poses. DOS still performs polygon
rasterization, depth resolution, mask blending, VGA upload and music-driven
presentation. The route, geometry, lettering coverage and all 21 cards retain
their original output. Missing/stale/corrupt drawing caches render live.

U2E.BKC adds about 52.5 MiB on disk and only 221 KiB of working memory. The
32 MiB DOS profile is unchanged. Build.py prepares the cache on the host using
a native C compiler and liblz4; pm_renderer.py refreshes it when its scene/math
signature changes. Release packaging includes the cache. See OPTIMIZATIONS.txt
for separate masks/faces/projection switches and reproduction commands.

Broader monitor/drive mesh LOD was tried and rejected: it removes just 3.6/4.2
percent of retained overview polygons while changing 219/218 pixels. The exact
baked visibility and projection path provides the useful improvement, without
risking the monitor seams or silhouettes again.

All 2031 DOS cache-playback hashes match the native host renderer; all 1963
existing continuous visual references match byte-for-byte. All 14 fixed visual
comparisons pass without updating any reference image. 92 host tests and the
protected-mode native kernel suite pass. Headless DOS tests also verify exact
live-render fallback for missing, stale and corrupt cache files.

Full playback at fixed 300000 cycles passes music cues and all 21 transitions:
capture/20261015-231353-029110. Close-pass mean image hold is 31.04 ms (32.2 FPS),
p95 42.8 ms and maximum 57.07 ms, with no holds above 100 ms. Previously, at
600000 cycles, these were 32.61/57.07/71.34 ms (30.7 FPS). The complete flight
renders 1972 authored frames, up from 1857. The new default is therefore fixed
300000 cycles. These are DOSBox-X measurements, not real-hardware MHz claims.
Three repeated samples at fixed 300000 cycles give these milliseconds/render
(the masks+faces intermediate uses one sample; all six image hashes match):
  Pose       Live        Masks       +Faces      +Projection
   420       77.817      55.383       32.033        23.800
   980       44.850      37.533       31.583        25.633
  1840       22.883      22.428       16.017        11.900
  2660       28.383      21.511       17.850        14.642
  3200       34.333      33.411       26.092        18.308
  3750       27.917      22.428       17.392        13.275
Aggregate time drops 54.46 percent for equal render counts in these six poses.
These uncapped kernel/scene timings include per-frame cache reading, decoding
and validation. Full playback remains limited to the authored 35 Hz timeline.
Measurements and validation identities: benchmarks/substantial-rendering.json.

Technical tour and release verification (2026-10-16)
--------------------------------------------------
The 21 credits now progress through processing/memory, storage, keyboard,
display and power/cooling. All entry beats and the 43:29 ending stay fixed.
Three cards add DOS-resolution functional diagrams: system timing, keyboard
matrix scanning and the display data path. Reference specifications stay
labelled; these illustrations do not claim to reproduce circuit wiring.
CPU, keyboard-controller and display-controller cards briefly show the whole
machine, isolate their board, then settle on their existing annotated detail.
The 0.8-second reveals use a shared palette and one streamed 16 KiB picture
buffer. More than 2.5 seconds remain still for reading. Static projects retain
the CRD1 path; CRD2 validates its frame count, duration and full file length.

Material ramps give plastic softer shading, metal cooler/high-contrast shading
and dark rubber a restrained matte response. CRT phosphor/lettering and the
original drone palette remain unchanged. The closing card uses a restrained
whole-machine composition and END OF TRANSMISSION caption, fading in place
on the existing final cue instead of sliding out.

verify_release.py unpacks a release into a temporary directory, verifies every
SHA256SUMS entry and required notices, then runs its shipped HEADLESS.SH from
outside the extracted directory. It checks complete playback, every credit
entry/end cue and that no packaged file changed. DOS sees only the extracted
runtime directory; no development model assets or guest compiler are needed.
  python3 RT1715/verify_release.py RT1715/build/releases/<release>.zip

Validation: 95 host tests pass. Headless playback 20261016-074856-201105
passes all 21 card entries and the original music/end cues. Fourteen fixed
views and 1963 continuous DOS frames have reviewed material references;
every continuous frame matches the native host bake exactly. The new archive
streaming path retains CRC-checked PPMs while keeping only pending frames raw.
The 288-file release was unpacked into a fresh temporary directory and its
shipped launcher completed headlessly in 175.48 seconds, with all hashes,
notices, transitions and exit checks passing. Evidence: benchmarks/technical-tour.json.

Component guide and single-card authoring (2026-10-16)
----------------------------------------------------
The first credit now opens the source-model main unit: its lid lifts clear
and its display board rises to expose the main board. The four callouts show
processing, video, drives and power. This is an explanatory exploded view;
source XY locations remain fixed and the offsets are not service instructions.
The timing, keyboard and video diagrams now include highlighted actual source
components. Short pulses connect these pictures to their functional roles;
the keyboard example travels from key to UB880D to host, then rests.
All seven animated cards leave at least 2.52 seconds still for reading. Entry
beats, all 21 slots and the 43:29 ending remain unchanged.

Picture labels use a minimum 9-pixel font rather than falling back to 7 pixels.
Secondary caption brightness increases from 187 to 221 before quantization.
Preview at 4:3, including the 320x240 small-size export, to judge legibility.
preview_credit.py renders one selected card on the host, exports exact DOS
quantized stills and APNG motion, and reports reading time without installing
or rebuilding the flyover. See assets/robotron/EDITING.txt for commands.

assets/robotron/claims.json maps all 63 nonempty caption lines to editorial,
observed, documented-design, reference-configuration, model or functional
classifications. Twenty-one source records include exact local locations,
short excerpts and SHA-256 identities. Packaging checks the caption text
against this reviewed index and includes CLAIMS.JSON and TECHNICAL-SOURCES.TXT.
The source index is readable without access to the development repositories.

Validation: 98 host tests pass. Playback 20261016-111819-127780 passes all
21 entries and original music/end cues. All 14 fixed views pass; only the
first-credit reference changes. Its sample now falls after the cutaway settles.
All 235 flyover runtime files retain their previous hashes, preserving the
reviewed 1963-frame motion baseline. The standalone keyboard-card preview is
byte-identical to its installed DOS card. Source hashes verify all 21 evidence
records. The 290-file release completed its fresh-extraction headless test in
175.14 seconds, including hashes, companion documents, cues and exit.
Evidence: benchmarks/component-guide.json.

Chapter preparation (2026-10-16)
--------------------------------
assets/robotron/chapters.json now records the short cut's scene IDs, executable
and module identities, tracker boundaries, state contracts and cue tolerances.
chapters.py validates this contract and emits scene-relative musical times:
  python3 RT1715/chapters.py --timing
  python3 RT1715/chapters.py --timing --capture RT1715/capture/<capture>
These commands inspect source modules and saved logs without rebuilding or
starting DOSBox. The current credits cover 104.12 seconds on their music clock.
The strict music reader still rejects unsupported tracker control flow; MUSIC1
must be audited before its timing can be used for new chapters.

run.py and verify_release.py share contract-driven cue validation, including
missing/duplicate events and the final credits cue. New captures save a hashed
chapters.json snapshot; releases include that snapshot as CHAPTERS.JSON and
validate against it. Older captures are revalidated before adopting the current
contract. Older releases retain compatibility with the default contract.

music.module_archive() supports the original two-slot STARTMUS archive layout.
The current build calls it with MUSIC0 only and produces exactly the same bytes
as before. A second module can be packed without rewriting either payload;
this does not yet implement musical transitions or a new DOS scene launcher.

Only the short cut is executable. The build checks its implemented contract;
new cuts need their own launcher adapter and explicit integration. State
contracts describe ownership obligations; they do not automatically reset VGA
or interrupt handlers. Scene-specific ports, standalone DOS scene previews,
MUSIC1 timing support and new launcher sequencing belong to the subsequent
prototype stages. See EXPANSION-PLAN.txt for the implementation order.

Validation: 104 host tests pass, including byte-identical single-module music
packing, two-module offsets/payloads, cue rejection and saved-capture replay.
The 291-file package passed fresh-extraction headless playback in 175.19 seconds
with all 21 credit entries, protected cues and unattended exit. Evidence:
benchmarks/chapter-foundation.json. DOS runtime binaries/assets were unchanged.

Expanded cuts (2026-10-16)
-------------------------
EXPANSION.txt documents optional expanded and extended cuts, isolated chapter
previews and the ten-effect study reel. The primary opening uses source-board
inspection, particles and a data tunnel; the longer cut adds source-masked CRT
entry/return, translucent component envelopes, interference and plasma. Both
original music modules are preserved, and SHORT.EXE retains the short version.
A bounded module-order handoff prevents stale tracker positions from starting
credits prematurely. All inherited flight cues and 21 credit slots pass.

Validation: 109 host tests pass. Both full cuts, an isolated CRT chapter, the
study reel and the preserved short launcher pass headless DOSBox-X playback.
Both release ZIPs pass fresh-extraction playback, runtime hashes, chapter cues,
credit schedules and unattended exit. Evidence: benchmarks/expansion.json.
The production flight runtime/assets remain byte-identical to the base cut.

Flight-only playback (no opening effects or credits):
  python3 RT1715/flight_only.py
  python3 RT1715/run.py --entry FLIGHT.EXE
See EXPANSION.txt for the difference between FLIGHT.EXE and SHORT.EXE.

Hardware chapter revision: dynamic component lens, source-board geometry,
key-to-display narrative and live 3D CRT continuation. See EXPANSION.txt.
Recommended playback for the extended cut: run.py --cycles 600000.

Disk label stability and closer final screen approach (2026-10-16)
----------------------------------------------------------------
The flight-and-credits cut now draws the source diskette paper label and hub
ring as filtered, unshaded surface details. Their original top surfaces and
height are preserved, while the hidden undersides are omitted. This avoids
depth ties with the jacket and unstable thin-triangle coverage during insertion;
it uses the existing filtered marking renderer rather than raising the paper
into the lever clearance. Mechanical timing and positions are unchanged.

The final screen-return camera moves from [0,-470,340] to [0,-390,350], aiming
at [0,-140,350]. This enlarges the captured OS lettering by roughly one third
and keeps the upper screen/prompt in view. The existing smooth turn and music
cues are retained. Build and play the main cut with:
  RT1715/build/host-python/bin/python RT1715/build.py --robotron
  RT1715/build/host-python/bin/python RT1715/run.py
The full MP4 remains build/robotron-preview.mp4.

Evidence: benchmarks/label-screen.json; before/after insertion film and final
camera comparisons: build/label-screen-review/. Host tests: 110 passed.
Final validation: capture/20261016-145305-609618 passed at 300000 cycles in
175.30 seconds wall time; original flight/credit music cues and all 21 cards
passed. Reviewed 1963 continuous DOS frames and accepted the intended label
and closing-camera changes; 14 fixed reference images pass after review.

Full-demo Robotron adaptation (2026-10-21, review draft)
------------------------------------------------------
FULL-DEMO-PLAN.txt records the separate whole-demo adaptation. This does not
replace the reviewed flight/credits cut or the optional expansion chapters.
FULL-DEMO-PROGRESS.txt describes implementation, host tools, attribution and
remaining review work. Build into a separate directory from the repository root:

  RT1715/build/host-python/bin/python RT1715/full_build.py \
    --output RT1715/build/full-remake
  python3 RT1715/full_capture.py RT1715/build/full-remake/dos \
    --output RT1715/build/full-remake/capture --cycles 300000 --timeout 2400

The full runtime entry is FULL.EXE. Capture uses headless DOSBox-X and closes
without prompts. Compilation, geometry conversion and bitmap preparation run
on the host. The build reuses the current reviewed build/dos flyover assets.
For separate original/remake comparisons with one original soundtrack:

  RT1715/build/host-python/bin/python RT1715/full_review.py \
    RT1715/build/full-reference/capture RT1715/build/full-remake/capture \
    RT1715/build/full-review

The local review browser is build/full-review/index.html. Each movie records
its source captures, measured audio offset and tracker/retrace boundaries.
A failed synchronization check is reported explicitly; footage is never
stretched. Generated artwork is a review draft. See assets/full-demo for
prompts, font/photo provenance and reference music cues. The die photo carries
CC BY-NC 4.0 attribution and a noncommercial condition; details are in
FULL-DEMO-PROGRESS.txt and assets/full-demo/lens/provenance.json.

The first review corrections update nine scenes; details and capture evidence
are in FULL-DEMO-PROGRESS.txt. The full cut now has its own five-second key-wall
flyover reveal, generated by full_flyover.py, and U2E.KEY selects matching
preroll color. The accepted standalone flyover files remain untouched.
Install requirements-robotron.txt for the explicit diskette-hole triangulation.

The next correction pass fixes the opening final-page XOR redraw, restores
the keycap's raised round body above its square skirt, and shades both water
and scrolling letters beneath the perforated tape. See FULL-DEMO-PROGRESS.txt
for the headless capture and synchronization evidence.

The shaded water-letter pixel walker is assembled on the host with NASM
(nasm must be on PATH). full_water_font.py regenerates the checked-in shaded
scroll bitmap from an explicitly supplied host font; regular builds use the
bitmap directly. The water palette preserves tape-first/water-second fades.

Selected reflection tape (2026-10-22): the improved 400x35 / 1x version,
with rectangular punches, uninterrupted blank feed leader and the ASCII Easter egg
THIS TAPE CANNOT PROVE WHAT IT SAYS. This is the default in full_build.py.
Use full_water.tape(..., hole_shape="round") for the retained round 1x
experiment. full_tape_hd.py and benchmarks/tape-hd.json retain the unselected
800x70 experiment. Neither is installed in the current full demo.
The latest diskette uses an 8-degree bank and non-overlapping label surfaces;
dancing words use 640 dots with wider, centered depth layers.
