# X-T30 session 2 (DSCF1552-1558) - analysis notes

Frames: DSCF1552 blank empty (flat-field), DSCF1553-1558 grounds+tape burst.
EXIF: X-T30 II, XF18-55 at 55mm, f/4-5, 1/100s, ISO200, manual. JPEG only (no RAF on card).
Scale: template mini-bar 776-779px/20mm all frames = 25.7 um/px; tape cm-digit spacing ~390px/cm = 25.6 um/px (agree ~0.5%). Crosshair H spans vary (particle crossings).
WARNING tape contamination: tape digit glyphs segment as ~2.6-3.5mm "particles".
Full-frame analyze DSCF1555 gave Dv50=2609um (FALSE, tape-driven). Corrected by cropping tape strip (top 3300px): N=1235, Dn50=328, Dv50=959, Dv10=458, Dv90=1464, W60=652, sweet=42.6%, coverage=1.74%, clump=2.93%.
Burst repeatability (same spread): DSCF1558 cropped N=1248 Dv50=962 (CV ~0.2%).
Fix for app (M3): ROI exclude bottom strip / tape-only-in-calib-frame rule. Tape ticks-only peek (numbers outside frame) if tape used in grounds frames.
Blur probe: values 203-274 on these frames vs empty-frame baseline ~56 (DSCF1547 session1) - iPhone-fixture threshold 400 does not transfer; recalibrate per domain.
