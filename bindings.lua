-- Optional Tesela focus shortcuts. Preserve Omarchy's split, help and layout keys.
o.bind("SUPER + SHIFT + H", "Focus on left window", hl.dsp.focus({ direction = "l" }))
o.bind("SUPER + SHIFT + J", "Focus on below window", hl.dsp.focus({ direction = "d" }))
o.bind("SUPER + SHIFT + K", "Focus on above window", hl.dsp.focus({ direction = "u" }))
o.bind("SUPER + SHIFT + L", "Focus on right window", hl.dsp.focus({ direction = "r" }))
