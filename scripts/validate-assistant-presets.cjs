const assert = require('node:assert/strict');
const Module = require('node:module');
const { test } = require('node:test');
const { THEME_PRESETS } = require('../out/presets.js');

const settings = new Map();
const originalLoad = Module._load;
let ThemeEngine;
try {
  Module._load = function loadWithVscodeMock(request, parent, isMain) {
    if (request === 'vscode') {
      return {
        ConfigurationTarget: { Global: 1 },
        workspace: {
          textDocuments: [],
          getConfiguration: (section) => ({
            get: (key, fallback) => settings.get(`${section}.${key}`) ?? fallback,
            update: async (key, value) => settings.set(`${section}.${key}`, value),
          }),
        },
      };
    }
    return originalLoad.call(this, request, parent, isMain);
  };
  ({ ThemeEngine } = require('../out/themeEngine.js'));
} finally {
  Module._load = originalLoad;
}

const assistantKeys = ['assistantView.descriptionForeground', 'assistantView.foreground', 'assistantView.linkForeground'];

test('only White Tuxedo and Skeleton Valley write Assistant canvas overrides when applied', async () => {
  for (const preset of THEME_PRESETS) {
    await ThemeEngine.applyPreset(preset);
    const applied = settings.get('workbench.colorCustomizations');
    const keys = Object.keys(applied).filter((key) => key.startsWith('assistantView.')).sort();
    const isCheckerboard = ['white-tuxedo', 'skeleton-valley'].includes(preset.id);
    assert.deepEqual(keys, isCheckerboard ? assistantKeys : [], preset.id);
    if (isCheckerboard) {
      assert.equal(settings.get('workbench.colorTheme'), 'SimpleTheme (Light Modern)', preset.id);
      for (const key of ['editor.background', 'foreground', 'sideBar.background', 'input.foreground', 'chat.requestBackground']) {
        assert.equal(applied[key], preset.colors[key], `${preset.id} must leave ${key} alone`);
      }
    }
  }
});
