import base from "./vite.config.js";

/** Used by tools/make_preview.py: everything in one script, no art copied. */
export default { ...base, publicDir: false, build: { ...base.build, modulePreload: false, rolldownOptions: { output: { codeSplitting: false } } } };
