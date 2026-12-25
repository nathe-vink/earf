// the gate's launch (coordinator, 25 Dec 15:48): back/forward cache on, paint holding on, no pre-commit input; the rest of
// Playwright's --disable-features defaults kept (checked against playwright-core's coreBundle.js here)
const PWD = ['AvoidUnnecessaryBeforeUnloadCheckSync', 'DestroyProfileOnBrowserClose', 'DialMediaRouteProvider', 'GlobalMediaControls', 'HttpsUpgrades', 'LensOverlay', 'MediaRouter', 'PaintHolding', 'ThirdPartyStoragePartitioning', 'BlockOriginHeaderModificationOnRedirect', 'Translate', 'AutoDeElevate', 'OptimizationHints', 'msForceBrowserSignIn', 'msEdgeUpdateLaunchServicesPreferredVersion'];
function launchOpts({ bf = true, hold = true, headed = false, display = null, extraArgs = [] } = {}) {
  const ignore = ['--allow-pre-commit-input']; const args = [...extraArgs];
  if (bf) ignore.push('--disable-back-forward-cache');
  if (hold) { ignore.push('--disable-features=' + PWD.join(',')); args.push('--disable-features=' + PWD.filter(f => f !== 'PaintHolding').join(',')); }
  const o = { channel: 'chromium', ignoreDefaultArgs: ignore, args };
  if (headed) { o.headless = false; o.env = Object.assign({}, process.env, display ? { DISPLAY: display } : {}); }
  return o;
}
module.exports = { launchOpts, PWD };
