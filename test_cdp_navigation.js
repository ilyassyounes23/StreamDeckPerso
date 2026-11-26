const http = require('http');
const { spawn } = require('child_process');

async function run() {
  console.log('[TEST] Launching headless Chrome with remote debugging on 9222...');
  const chromePath = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
  const chrome = spawn(chromePath, [
    '--headless=new',
    '--remote-debugging-port=9222',
    '--disable-gpu',
    '--no-sandbox',
    'about:blank'
  ]);

  // Wait 1.5s for Chrome to open
  await new Promise(r => setTimeout(r, 1500));

  try {
    const listRes = await fetch('http://127.0.0.1:9222/json');
    const tabs = await listRes.json();
    const tab = tabs[0];
    console.log('[TEST] Attached to tab:', tab.title);

    const ws = new WebSocket(tab.webSocketDebuggerUrl);
    await new Promise(r => { ws.onopen = r; });

    let msgId = 1;
    function send(method, params = {}) {
      return new Promise((resolve) => {
        const id = msgId++;
        const handler = (evt) => {
          const msg = JSON.parse(evt.data);
          if (msg.id === id) {
            ws.removeEventListener('message', handler);
            resolve(msg.result);
          }
        };
        ws.addEventListener('message', handler);
        ws.send(JSON.stringify({ id, method, params }));
      });
    }

    // Enable console and runtime
    ws.addEventListener('message', (evt) => {
      const msg = JSON.parse(evt.data);
      if (msg.method === 'Runtime.consoleAPICalled') {
        console.log(`[BROWSER CONSOLE ${msg.params.type.toUpperCase()}]`, msg.params.args.map(a => a.value || a.description).join(' '));
      }
      if (msg.method === 'Runtime.exceptionThrown') {
        console.error('[BROWSER EXCEPTION]', msg.params.exceptionDetails.text, msg.params.exceptionDetails.exception?.description);
      }
    });

    await send('Runtime.enable');
    await send('Page.enable');

    console.log('[TEST] Navigating to index.html...');
    await send('Page.navigate', { url: 'file:///D:/StreamDeckPerso/android_app/app/src/main/assets/www/index.html' });

    // Wait 2s for scripts to run
    await new Promise(r => setTimeout(r, 2000));

    // Evaluate initial state
    const evalRes1 = await send('Runtime.evaluate', {
      expression: `
        (() => {
          const tabSettings = document.getElementById('tab-settings');
          const tabCatalog = document.getElementById('tab-catalog');
          const viewSettings = document.getElementById('view-settings');
          const viewHome = document.getElementById('view-home');
          const appLoaded = typeof window.app !== 'undefined';
          return {
            appLoaded,
            tabSettingsExists: !!tabSettings,
            tabCatalogExists: !!tabCatalog,
            viewHomeActive: viewHome ? viewHome.classList.contains('active') : false,
            viewSettingsActive: viewSettings ? viewSettings.classList.contains('active') : false
          };
        })()
      `,
      returnByValue: true
    });
    console.log('[TEST] Initial DOM State:', evalRes1.result.value);

    // Simulate click on #tab-settings
    console.log('[TEST] Simulating click on #tab-settings...');
    const clickSettingsRes = await send('Runtime.evaluate', {
      expression: `
        (() => {
          const tab = document.getElementById('tab-settings');
          if (!tab) return { error: 'tab-settings not found' };
          tab.click();
          const viewDashboard = document.getElementById('view-dashboard');
          const viewSettings = document.getElementById('view-settings');
          const viewCatalog = document.getElementById('view-catalog');
          return {
            clicked: true,
            tabSettingsActiveClass: tab.classList.contains('active'),
            viewDashboardActive: viewDashboard ? viewDashboard.classList.contains('active') : false,
            viewSettingsActive: viewSettings ? viewSettings.classList.contains('active') : false,
            viewSettingsDisplay: viewSettings ? window.getComputedStyle(viewSettings).display : 'none'
          };
        })()
      `,
      returnByValue: true
    });
    if (clickSettingsRes.exceptionDetails) {
      console.error('[TEST] Click #tab-settings EXCEPTION:', clickSettingsRes.exceptionDetails);
    } else {
      console.log('[TEST] Click #tab-settings result:', clickSettingsRes.result.value);
    }

    // Simulate click on #tab-catalog
    console.log('[TEST] Simulating click on #tab-catalog...');
    const clickCatalogRes = await send('Runtime.evaluate', {
      expression: `
        (() => {
          const tab = document.getElementById('tab-catalog');
          if (!tab) return { error: 'tab-catalog not found' };
          tab.click();
          const viewCatalog = document.getElementById('view-catalog');
          return {
            clicked: true,
            tabCatalogActiveClass: tab.classList.contains('active'),
            viewCatalogActive: viewCatalog.classList.contains('active'),
            viewCatalogDisplay: window.getComputedStyle(viewCatalog).display
          };
        })()
      `,
      returnByValue: true
    });
    console.log('[TEST] Click #tab-catalog result:', clickCatalogRes.result.value);

    // Test elementFromPoint to ensure no invisible overlay intercepts clicks
    console.log('[TEST] Checking elementFromPoint for #tab-settings and #tab-catalog...');
    const hitTest = await send('Runtime.evaluate', {
      expression: `
        (() => {
          const tabSettings = document.getElementById('tab-settings');
          const tabCatalog = document.getElementById('tab-catalog');
          const rectS = tabSettings.getBoundingClientRect();
          const rectC = tabCatalog.getBoundingClientRect();
          const elAtS = document.elementFromPoint(rectS.left + rectS.width / 2, rectS.top + rectS.height / 2);
          const elAtC = document.elementFromPoint(rectC.left + rectC.width / 2, rectC.top + rectC.height / 2);
          return {
            tabSettingsTarget: elAtS.id || elAtS.tagName,
            tabSettingsIsSelfOrChild: tabSettings.contains(elAtS),
            tabCatalogTarget: elAtC.id || elAtC.tagName,
            tabCatalogIsSelfOrChild: tabCatalog.contains(elAtC)
          };
        })()
      `,
      returnByValue: true
    });
    console.log('[TEST] Hit test results:', hitTest.result.value);

    // Test offline navigation: companion disconnected
    console.log('[TEST] Testing navigation when companion is disconnected (offline)...');
    const offlineTest = await send('Runtime.evaluate', {
      expression: `
        (() => {
          if (window.app) {
            window.app.setConnectionState('disconnected', 'Déconnecté');
          }
          // Click tab-dashboard then tab-settings
          document.getElementById('tab-dashboard').click();
          const dashboardActiveAfterDashboardClick = document.getElementById('view-dashboard').classList.contains('active');
          document.getElementById('tab-settings').click();
          const dashboardActiveAfterSettingsClick = document.getElementById('view-dashboard').classList.contains('active');
          const settingsActive = document.getElementById('view-settings').classList.contains('active');
          return {
            dashboardSwitchedOn: dashboardActiveAfterDashboardClick,
            dashboardSwitchedOff: !dashboardActiveAfterSettingsClick,
            settingsSwitchedOn: settingsActive,
            offlineSwitchWorked: dashboardActiveAfterDashboardClick && !dashboardActiveAfterSettingsClick && settingsActive,
            statusPillText: document.getElementById('conn-text').textContent
          };
        })()
      `,
      returnByValue: true
    });
    if (offlineTest.exceptionDetails) {
      console.error('[TEST] Offline navigation EXCEPTION:', offlineTest.exceptionDetails);
    } else {
      console.log('[TEST] Offline navigation result:', offlineTest.result.value);
    }

    ws.close();
  } finally {
    chrome.kill();
    console.log('[TEST] Chrome terminated.');
  }
}

run().catch(console.error);
