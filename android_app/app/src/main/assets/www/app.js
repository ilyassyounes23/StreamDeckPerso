// Stream Deck Perso - Mobile Client v1.3.0 (Hardware Controller + Pure Deck Fullscreen)
// 100% existing WebSocket, telemetry, catalog & action execution logic preserved.

const KEY_THEMES = {
  carbon:  { name: "Carbone",    top: "#232938", mid: "#191E2A", bot: "#11151E", accent: "",        glow: "rgba(255,255,255,0.22)", icon: "#F1F5F9" },
  cyan:    { name: "Cyan Deck",  top: "#163140", mid: "#112430", bot: "#0C1922", accent: "#00E5FF", glow: "rgba(0,229,255,0.45)",   icon: "#00E5FF" },
  discord: { name: "Discord",    top: "#262B52", mid: "#1C203D", bot: "#13162B", accent: "#5865F2", glow: "rgba(88,101,242,0.5)",   icon: "#8B9BFF" },
  spotify: { name: "Spotify",    top: "#153624", mid: "#10281B", bot: "#0B1B12", accent: "#1DB954", glow: "rgba(29,185,84,0.48)",   icon: "#1DB954" },
  purple:  { name: "Violet",     top: "#2D1C42", mid: "#211432", bot: "#170D23", accent: "#A855F7", glow: "rgba(168,85,247,0.48)",  icon: "#C084FC" },
  blue:    { name: "Cobalt",     top: "#172A4A", mid: "#111F38", bot: "#0C1527", accent: "#3B82F6", glow: "rgba(59,130,246,0.48)",  icon: "#60A5FA" },
  emerald: { name: "Émeraude",   top: "#13352D", mid: "#0E2721", bot: "#091A16", accent: "#10B981", glow: "rgba(16,185,129,0.45)",  icon: "#34D399" },
  amber:   { name: "Ambre Or",   top: "#3B2D14", mid: "#2C210E", bot: "#1E1609", accent: "#F59E0B", glow: "rgba(245,158,11,0.45)",  icon: "#FBBF24" },
  pink:    { name: "Magenta",    top: "#40162E", mid: "#2F1022", bot: "#200B17", accent: "#EC4899", glow: "rgba(236,72,153,0.45)",  icon: "#F472B6" },
  red:     { name: "Studio Red", top: "#3F171A", mid: "#2E1113", bot: "#200B0D", accent: "#EF4444", glow: "rgba(239,68,68,0.48)",   icon: "#F87171" }
};

const ICON_LIBRARY = {
  play_pause: `<svg viewBox="0 0 24 24" fill="currentColor"><path d="M3 5v14l8-7-8-7zm11 0v14h2.5V5H14zm4.5 0v14H21V5h-2.5z"/></svg>`,
  play:       `<svg viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>`,
  pause:      `<svg viewBox="0 0 24 24" fill="currentColor"><path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z"/></svg>`,
  next:       `<svg viewBox="0 0 24 24" fill="currentColor"><path d="M6 18l8.5-6L6 6v12zM16 6v12h2V6h-2z"/></svg>`,
  prev:       `<svg viewBox="0 0 24 24" fill="currentColor"><path d="M6 6h2v12H6zm3.5 6l8.5 6V6l-8.5 6z"/></svg>`,
  mic:        `<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3z"/><path d="M17 11c0 2.76-2.24 5-5 5s-5-2.24-5-5H5c0 3.53 2.61 6.43 6 6.92V21h2v-3.08c3.39-.49 6-3.39 6-6.92h-2z"/></svg>`,
  mic_off:    `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="1" y1="1" x2="23" y2="23"/><path d="M9 9v3a3 3 0 0 0 5.12 2.12M15 9.34V4a3 3 0 0 0-5.94-.6"/><path d="M17 16.95A7 7 0 0 1 5 12v-2m14 0v2a7 7 0 0 1-.11 1.23"/><line x1="12" y1="19" x2="12" y2="23"/><line x1="8" y1="23" x2="16" y2="23"/></svg>`,
  headphones: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 18v-6a9 9 0 0 1 18 0v6"/><path d="M21 19a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3zM3 19a2 2 0 0 0 2 2h1a2 2 0 0 0 2-2v-3a2 2 0 0 0-2-2H3z"/></svg>`,
  vol_mute:   `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><line x1="23" y1="9" x2="17" y2="15"/><line x1="17" y1="9" x2="23" y2="15"/></svg>`,
  vol_up:     `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14M15.54 8.46a5 5 0 0 1 0 7.07"/></svg>`,
  vol_down:   `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M15.54 8.46a5 5 0 0 1 0 7.07"/></svg>`,
  spotify:    `<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2C6.477 2 2 6.477 2 12s4.477 10 10 10 10-4.477 10-10S17.523 2 12 2zm4.586 14.424a.623.623 0 0 1-.857.207c-2.348-1.435-5.304-1.76-8.785-.964a.625.625 0 0 1-.28-1.218c3.808-.87 7.076-.496 9.715 1.118a.623.623 0 0 1 .207.857zm1.225-2.723a.78.78 0 0 1-1.072.257c-2.687-1.652-6.785-2.131-9.965-1.166a.78.78 0 1 1-.453-1.493c3.632-1.102 8.147-.568 11.233 1.33a.78.78 0 0 1 .257 1.072zm.105-2.835C14.692 8.95 9.375 8.775 6.297 9.71a.936.936 0 1 1-.546-1.791c3.535-1.073 9.404-.87 13.14 1.348a.936.936 0 0 1-1.075 1.599z"/></svg>`,
  monitor:    `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="3" width="20" height="14" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg>`,
  folder:     `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/></svg>`,
  note:       `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>`,
  cpu:        `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><line x1="9" y1="1" x2="9" y2="4"/><line x1="15" y1="1" x2="15" y2="4"/><line x1="9" y1="20" x2="9" y2="23"/><line x1="15" y1="20" x2="15" y2="23"/><line x1="20" y1="9" x2="23" y2="9"/><line x1="20" y1="14" x2="23" y2="14"/><line x1="1" y1="9" x2="4" y2="9"/><line x1="1" y1="14" x2="4" y2="14"/></svg>`,
  camera:     `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/></svg>`,
  globe:      `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>`,
  terminal:   `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="4 17 10 11 4 5"/><line x1="12" y1="19" x2="20" y2="19"/></svg>`,
  bolt:       `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>`,
  lock:       `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>`,
  power:      `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18.36 6.64a9 9 0 1 1-12.73 0"/><line x1="12" y1="2" x2="12" y2="12"/></svg>`,
  star:       `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>`,
  music:      `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/></svg>`,
  gamepad:    `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="6" y1="12" x2="10" y2="12"/><line x1="8" y1="10" x2="8" y2="14"/><line x1="15" y1="13" x2="15.01" y2="13"/><line x1="18" y1="11" x2="18.01" y2="11"/><rect x="2" y="6" width="20" height="12" rx="4"/></svg>`,
  rocket:     `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/><path d="M12 15l-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/></svg>`,
  window:     `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="2"/><line x1="3" y1="9" x2="21" y2="9"/></svg>`,
  back_folder:`<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polyline points="9 14 4 9 9 4"/><path d="M20 20v-7a4 4 0 0 0-4-4H4"/></svg>`
};

class StreamDeckApp {
  constructor() {
    this.ws = null;
    this.connectionEpoch = 0;
    this.isConnected = false;
    this.isConnecting = false;
    this.authFailed = false;
    this.reconnectTimer = null;
    this.editMode = false;
    this.isFullscreen = false;
    this.isSettingsDirty = false;
    this.toastTimeout = null;
    this._lastActionTimes = {};

    // Connection configuration (starts empty on fresh install so auto-discovery configures it seamlessly)
    const savedIp = localStorage.getItem("sd_ip");
    this.serverIp = (savedIp && savedIp.trim()) ? savedIp.trim() : "";
    this.serverPort = localStorage.getItem("sd_port") || "8765";
    this.serverSecret = localStorage.getItem("sd_secret") || "1234";
    this.pcName = "PC Windows";
    this._discoverySilent = false;
    this._reconnectAttempts = 0;

    // Catalog & preserved Favorites + Preferences
    this.catalog = [];
    this.favorites = JSON.parse(localStorage.getItem("sd_favorites") || "[]");
    this.preferredGpu = localStorage.getItem("sd_pref_gpu") || "dedicated";
    this.preferredBrowser = localStorage.getItem("sd_pref_browser") || "chrome";

    this.latestStats = {
      cpu: { percent: 0, history: [] },
      gpu_active: { percent: 0, history: [] },
      gpus: [],
      media: null
    };

    // Live reactive visual state for dynamic keys (Video, Discord, Spotify, Desktop)
    this.liveKeyState = {
      act_001: { label: "Lecture / Pause", sub: "Média en cours", icon: "play_pause", liveColor: "" },
      act_071: { label: "Micro Discord", sub: "Micro en fond", icon: "mic", liveColor: "" },
      act_101: { label: "Bureau", sub: "Minimiser / Rest.", icon: "monitor", liveColor: "" },
      act_002: { label: "Spotify", sub: "Ouvrir / Focus", icon: "spotify", liveColor: "" }
    };

    // Ensure default required favorites (exact preservation from existing codebase)
    const requiredDefaults = [
      "act_036", "act_037", "act_038", "act_072", "act_181", "act_221", "act_291"
    ];
    if (this.favorites.length === 0) {
      this.favorites = [...requiredDefaults];
      this.saveFavorites();
    } else {
      let modified = false;
      for (const req of requiredDefaults) {
        if (!this.favorites.includes(req)) {
          this.favorites.push(req);
          modified = true;
        }
      }
      if (modified) this.saveFavorites();
    }

    // Profiles, Pages & Folder Navigation State
    this.deckState = this.loadOrMigrateDeckState();
    this.currentPageIndex = 0;
    this.folderStack = []; // Array of { pageIdx, slotIdx, name, pages }

    // Computed grid metrics
    this.gridCols = 3;
    this.gridRows = 4;
    this.tileSize = 92;

    // Editor state
    this.editingContext = null; // { pageIdx, slotIdx, keyObj }
    this.editorDraft = null;
    this.unlockTapTime = 0;
  }

  // =========================================================
  // INITIALIZATION & LIFECYCLE
  // =========================================================
  init() {
    this.populateConfigInputs(false);
    this.updatePreferredSelects();
    this.updateNativeVersionLabel();
    this.setupDeckGestures();
    this.setupPureDeckExitControls();
    this.setupResizeObserver();

    this.loadCatalog();
    this.renderDeck();

    // QR Code / URL parameters pairing support preserved
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has("ip") && urlParams.has("secret")) {
      this.serverIp = urlParams.get("ip");
      this.serverSecret = urlParams.get("secret");
      if (urlParams.has("port")) this.serverPort = urlParams.get("port");
      this.saveConfig();
      this.populateConfigInputs(true);
    }

    if (this.serverIp && this.serverSecret) {
      this.connectWebSocket();
    } else {
      this.setConnectionState("connecting", "Recherche PC…");
      this.showConfigStatus("info", "Recherche automatique du PC sur votre réseau Wi-Fi...");
      this.autoDiscoverPC(true);
    }
  }

  updateNativeVersionLabel() {
    try {
      if (window.AndroidBridge && typeof window.AndroidBridge.getAppVersion === "function") {
        const ver = window.AndroidBridge.getAppVersion();
        const el = document.getElementById("build-android-info");
        if (el && ver) el.textContent = ver;
      }
    } catch (e) {}
  }

  updatePreferredSelects() {
    const bSel = document.getElementById("cfg-browser");
    const gSel = document.getElementById("cfg-gpu");
    if (bSel) bSel.value = this.preferredBrowser;
    if (gSel) gSel.value = this.preferredGpu;
  }

  triggerHaptic(style = "tap") {
    try {
      if (window.AndroidBridge && typeof window.AndroidBridge.triggerHaptic === "function") {
        window.AndroidBridge.triggerHaptic(style);
        return;
      }
    } catch (e) {}
    if (navigator.vibrate) {
      try {
        navigator.vibrate(style === "long" ? 28 : 16);
      } catch (e) {}
    }
  }

  // =========================================================
  // PROFILE / PAGE DATA MODEL & MIGRATION
  // =========================================================
  getPageCapacity() {
    return this.deckState.layoutPreset === "3x5" ? 15 : 12;
  }

  loadOrMigrateDeckState() {
    try {
      const saved = localStorage.getItem("sd_deck_profiles_v3");
      if (saved) {
        const parsed = JSON.parse(saved);
        if (parsed && Array.isArray(parsed.profiles) && parsed.profiles.length > 0) {
          if (!parsed.layoutPreset) parsed.layoutPreset = "3x4";
          return parsed;
        }
      }
    } catch (e) {}

    // Initial migration preserving ALL 4 core priority keys + ALL existing favorites!
    const coreKeys = [
      this.makeKeySlot("act_001", "Lecture / Pause", "Média en cours", "play_pause", "cyan", { mechanism: "gsmtc_media" }),
      this.makeKeySlot("act_071", "Micro Discord", "Micro en fond", "mic", "discord", { action: "discord_mute" }),
      this.makeKeySlot("act_101", "Bureau", "Win + D", "monitor", "purple", { mechanism: "system_hotkey", preset_data: { keys: ["win", "d"] } }),
      this.makeKeySlot("act_002", "Spotify", "Ouvrir / Focus", "spotify", "spotify", { action: "spotify_launch" })
    ];

    const favKeys = this.favorites.map(actId => this.buildDefaultKeyForActionId(actId));
    const allInitial = [...coreKeys, ...favKeys];

    const pageSize = 12;
    const pages = [];
    for (let i = 0; i < Math.max(1, Math.ceil(allInitial.length / pageSize)); i++) {
      const slice = allInitial.slice(i * pageSize, (i + 1) * pageSize);
      while (slice.length < pageSize) slice.push(null);
      pages.push({
        id: "page_" + (i + 1),
        name: "Page " + (i + 1),
        keys: slice
      });
    }

    const initialState = {
      activeProfileId: "prof_main",
      layoutPreset: "3x4",
      profiles: [
        {
          id: "prof_main",
          name: "Principal",
          pages
        }
      ]
    };
    localStorage.setItem("sd_deck_profiles_v3", JSON.stringify(initialState));
    return initialState;
  }

  saveDeckState() {
    localStorage.setItem("sd_deck_profiles_v3", JSON.stringify(this.deckState));
  }

  makeKeySlot(actionId, label, sub, icon, color, actionData = {}, kind = "action") {
    return {
      uid: "k_" + Math.random().toString(36).slice(2, 9),
      kind,
      actionId,
      actionData,
      label,
      sub,
      icon,
      color,
      folderPages: kind === "folder" ? [{ id: "fp_1", name: label || "Dossier", keys: new Array(12).fill(null) }] : undefined
    };
  }

  guessVisualForAction(actionId, item = null) {
    const id = actionId || "";
    const cat = item?.category || "";
    const title = (item?.title || "").toLowerCase();

    if (id === "act_001") return { icon: "play_pause", color: "cyan", label: "Lecture / Pause", sub: "Média en cours" };
    if (id === "act_002") return { icon: "spotify", color: "spotify", label: "Spotify", sub: "Ouvrir / Focus" };
    if (id === "act_003") return { icon: "next", color: "cyan", label: "Piste suiv.", sub: "Média" };
    if (id === "act_004") return { icon: "prev", color: "cyan", label: "Piste préc.", sub: "Média" };
    if (id === "act_036") return { icon: "vol_mute", color: "red", label: "Son Muet", sub: "Audio PC" };
    if (id === "act_037") return { icon: "vol_up", color: "blue", label: "Volume +", sub: "+5%" };
    if (id === "act_038") return { icon: "vol_down", color: "blue", label: "Volume −", sub: "−5%" };
    if (id === "act_071") return { icon: "mic", color: "discord", label: "Micro Discord", sub: "Micro en fond" };
    if (id === "act_072") return { icon: "headphones", color: "discord", label: "Casque Discord", sub: "Sourdine" };
    if (id === "act_101") return { icon: "monitor", color: "purple", label: "Bureau", sub: "Win + D" };
    if (id === "act_181") return { icon: "note", color: "purple", label: "OneNote", sub: "Notes" };
    if (id === "act_221") return { icon: "folder", color: "amber", label: "Polices", sub: "Dossier" };
    if (id === "act_291") return { icon: "cpu", color: "emerald", label: "CPU Info", sub: "Moniteur" };

    if (cat === "multimedia") return { icon: "play", color: "cyan", label: item?.title || id, sub: "Multimédia" };
    if (cat === "audio") return { icon: "vol_up", color: "blue", label: item?.title || id, sub: "Audio" };
    if (cat === "discord") return { icon: "mic", color: "discord", label: item?.title || id, sub: "Discord" };
    if (cat === "windows") return { icon: "window", color: "purple", label: item?.title || id, sub: "Fenêtre" };
    if (cat === "screenshots") return { icon: "camera", color: "pink", label: item?.title || id, sub: "Capture" };
    if (cat === "apps") return { icon: "rocket", color: "emerald", label: item?.title || id, sub: "App" };
    if (cat === "folders") return { icon: "folder", color: "amber", label: item?.title || id, sub: "Dossier" };
    if (cat === "navigation") return { icon: "globe", color: "blue", label: item?.title || id, sub: "Web" };
    if (cat === "system") return { icon: "bolt", color: "red", label: item?.title || id, sub: "Système" };
    if (title.includes("spotify")) return { icon: "spotify", color: "spotify", label: item?.title || id, sub: "Spotify" };

    return { icon: "bolt", color: "carbon", label: item?.title || id, sub: item?.prerequisites || "Prêt" };
  }

  buildDefaultKeyForActionId(actId) {
    const item = this.catalog.find(c => c.id === actId) || null;
    const vis = this.guessVisualForAction(actId, item);
    return this.makeKeySlot(
      actId,
      vis.label,
      vis.sub,
      vis.icon,
      vis.color,
      item ? { ...item } : { id: actId }
    );
  }

  getActiveProfile() {
    let p = this.deckState.profiles.find(pr => pr.id === this.deckState.activeProfileId);
    if (!p) {
      p = this.deckState.profiles[0];
      this.deckState.activeProfileId = p.id;
    }
    return p;
  }

  getCurrentPagesArray() {
    if (this.folderStack.length > 0) {
      return this.folderStack[this.folderStack.length - 1].pages;
    }
    return this.getActiveProfile().pages;
  }

  syncCatalogDetailsIntoKeys() {
    if (!this.catalog || this.catalog.length === 0) return;
    let changed = false;
    const patchPages = (pages) => {
      pages.forEach(pg => {
        pg.keys.forEach(k => {
          if (!k) return;
          if (k.kind === "folder" && Array.isArray(k.folderPages)) {
            patchPages(k.folderPages);
          } else if (k.actionId) {
            const catItem = this.catalog.find(c => c.id === k.actionId);
            if (catItem) {
              // Refresh full preset payload if key only had {id} placeholder from migration
              if (!k.actionData || (!k.actionData.mechanism && !k.actionData.action && Object.keys(k.actionData).length <= 1)) {
                k.actionData = { ...catItem };
                const vis = this.guessVisualForAction(k.actionId, catItem);
                if (k.label === k.actionId) k.label = vis.label;
                if (k.sub === "Prêt") k.sub = vis.sub;
                if (k.icon === "bolt") k.icon = vis.icon;
                if (k.color === "carbon") k.color = vis.color;
                changed = true;
              }
            }
          }
        });
      });
    };
    this.deckState.profiles.forEach(p => patchPages(p.pages));
    if (changed) {
      this.saveDeckState();
      this.renderDeck();
    }
  }

  // =========================================================
  // 1:1 RESPONSIVE GRID ENGINE & RENDERING
  // =========================================================
  setupResizeObserver() {
    const vp = document.getElementById("pages-viewport");
    if (vp && typeof ResizeObserver !== "undefined") {
      const ro = new ResizeObserver(() => this.recalculateGridGeometry());
      ro.observe(vp);
    }
    window.addEventListener("resize", () => this.recalculateGridGeometry());
    window.addEventListener("orientationchange", () => setTimeout(() => this.recalculateGridGeometry(), 120));
  }

  /**
   * Calcule la taille exacte des touches en pixels afin que chaque touche reste strictement
   * carrée (aspect-ratio 1:1) et tienne sans coupure en Portrait comme en Paysage ou Pure Deck.
   */
  recalculateGridGeometry() {
    const vp = document.getElementById("pages-viewport");
    if (!vp) return;
    const rect = vp.getBoundingClientRect();
    if (rect.width < 20 || rect.height < 20) return;

    const isLandscape = rect.width > rect.height;
    const preset = this.deckState.layoutPreset || "3x4";
    let cols, rows;
    if (preset === "3x5") {
      cols = isLandscape ? 5 : 3;
      rows = isLandscape ? 3 : 5;
    } else {
      cols = isLandscape ? 4 : 3;
      rows = isLandscape ? 3 : 4;
    }

    const padX = this.isFullscreen ? 12 : 10;
    const padY = this.isFullscreen ? 12 : 8;
    const availW = Math.max(120, rect.width - padX * 2);
    const availH = Math.max(100, rect.height - padY * 2);

    const gutter = Math.max(7, Math.min(15, Math.round(Math.min(availW, availH) * 0.032)));
    const maxTileW = (availW - gutter * (cols - 1)) / cols;
    const maxTileH = (availH - gutter * (rows - 1)) / rows;
    let size = Math.floor(Math.min(maxTileW, maxTileH));

    // In normal mode on short landscape phones, guarantee minimum touch comfort if needed
    if (!this.isFullscreen && isLandscape && size < 64) {
      size = Math.min(Math.floor(maxTileW), 82);
    }
    size = Math.max(46, Math.min(148, size));

    this.gridCols = cols;
    this.gridRows = rows;
    this.tileSize = size;

    const rootStyle = document.documentElement.style;
    rootStyle.setProperty("--tile-size", size + "px");
    rootStyle.setProperty("--grid-cols", String(cols));
    rootStyle.setProperty("--grid-rows", String(rows));
    rootStyle.setProperty("--grid-gutter", gutter + "px");

    // Realign track offset cleanly after resize
    this.applyTrackTransform(false);
  }

  renderDeck() {
    const pages = this.getCurrentPagesArray();
    if (this.currentPageIndex >= pages.length) this.currentPageIndex = Math.max(0, pages.length - 1);

    const track = document.getElementById("pages-track");
    const dotsEl = document.getElementById("page-dots");
    const folderBar = document.getElementById("folder-bar");
    const folderTitle = document.getElementById("folder-title");
    const addPageBtn = document.getElementById("btn-add-page-inline");
    if (!track || !dotsEl) return;

    const inFolder = this.folderStack.length > 0;
    if (folderBar) {
      folderBar.classList.toggle("hidden", !inFolder);
      if (inFolder && folderTitle) {
        folderTitle.textContent = this.folderStack[this.folderStack.length - 1].name || "Dossier";
      }
    }

    if (addPageBtn) {
      addPageBtn.classList.toggle("hidden", !this.editMode);
    }

    const cap = this.getPageCapacity();
    track.innerHTML = "";
    dotsEl.innerHTML = "";

    pages.forEach((page, pIdx) => {
      while (page.keys.length > cap && page.keys[page.keys.length - 1] === null) {
        page.keys.pop();
      }
      while (page.keys.length < cap) page.keys.push(null);

      const pageEl = document.createElement("div");
      pageEl.className = "deck-page";
      pageEl.dataset.pageIndex = String(pIdx);

      const gridEl = document.createElement("div");
      gridEl.className = "keycap-grid";

      const visibleSlots = page.keys.length;
      for (let sIdx = 0; sIdx < visibleSlots; sIdx++) {
        // Inside folder, reserve slot 0 on Page 0 for physical Back button if unoccupied or dedicated
        if (inFolder && pIdx === 0 && sIdx === 0) {
          gridEl.appendChild(this.createFolderBackKeyEl());
          continue;
        }
        const keyObj = page.keys[sIdx] || null;
        gridEl.appendChild(this.createKeycapEl(keyObj, pIdx, sIdx));
      }

      pageEl.appendChild(gridEl);
      track.appendChild(pageEl);

      // Page Dot
      const dot = document.createElement("button");
      dot.type = "button";
      dot.className = "page-dot" + (pIdx === this.currentPageIndex ? " active" : "");
      dot.title = page.name || ("Page " + (pIdx + 1));
      dot.onclick = () => this.goToPage(pIdx);
      dotsEl.appendChild(dot);
    });

    this.updateProfilePillLabel();
    this.recalculateGridGeometry();
  }

  createFolderBackKeyEl() {
    const el = document.createElement("div");
    el.className = "keycap";
    el.dataset.special = "folder_back";
    el.style.setProperty("--key-bg-top", "#272C3A");
    el.style.setProperty("--key-bg-mid", "#1C202B");
    el.style.setProperty("--key-bg-bot", "#13161E");
    el.style.setProperty("--key-accent", "#94A3B8");
    el.style.setProperty("--key-glow", "rgba(148,163,184,0.4)");
    el.style.setProperty("--key-icon-color", "#E2E8F0");
    el.innerHTML = `
      <div class="keycap-face">
        <span class="keycap-accent-bar"></span>
        <div class="keycap-flash"></div>
        <div class="key-icon">${ICON_LIBRARY.back_folder}</div>
        <div class="key-text">
          <span class="key-label">Retour</span>
          <span class="key-sub">Fermer dossier</span>
        </div>
      </div>
    `;
    return el;
  }

  createKeycapEl(keyObj, pIdx, sIdx) {
    const el = document.createElement("div");
    el.dataset.pageIdx = String(pIdx);
    el.dataset.slotIdx = String(sIdx);

    if (!keyObj) {
      el.className = "keycap is-empty";
      el.innerHTML = `
        <div class="keycap-face">
          <span class="empty-plus">+</span>
        </div>
      `;
      return el;
    }

    el.className = "keycap";
    el.dataset.uid = keyObj.uid || "";
    el.dataset.actionId = keyObj.actionId || "";

    const theme = KEY_THEMES[keyObj.color] || KEY_THEMES.carbon;
    el.style.setProperty("--key-bg-top", theme.top);
    el.style.setProperty("--key-bg-mid", theme.mid);
    el.style.setProperty("--key-bg-bot", theme.bot);
    el.style.setProperty("--key-accent", theme.accent || "transparent");
    el.style.setProperty("--key-glow", theme.glow);
    el.style.setProperty("--key-icon-color", theme.icon);

    // Apply live state overrides if key tracks dynamic Windows/Discord/Media state
    let dispLabel = keyObj.label || "Action";
    let dispSub = keyObj.sub || "";
    let iconKey = keyObj.kind === "folder" ? (keyObj.icon || "folder") : (keyObj.icon || "bolt");
    let liveColor = "";

    const live = keyObj.actionId ? this.liveKeyState[keyObj.actionId] : null;
    if (live && keyObj.kind !== "folder") {
      if (live.label && keyObj.actionId === "act_001") dispLabel = live.label;
      if (live.sub) dispSub = live.sub;
      if (live.icon && (keyObj.actionId === "act_001" || keyObj.actionId === "act_071")) {
        iconKey = live.icon;
      }
      if (live.liveColor) liveColor = live.liveColor;
    }

    const svgHtml = ICON_LIBRARY[iconKey] || ICON_LIBRARY.bolt;

    el.innerHTML = `
      <span class="edit-corner-badge">
        <svg viewBox="0 0 24 24" width="10" height="10" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/></svg>
      </span>
      <div class="keycap-face">
        <span class="keycap-accent-bar"></span>
        <div class="keycap-flash"></div>
        <span class="key-live-dot" style="${liveColor ? `--key-live-color:${liveColor};` : "display:none;"}"></span>
        <div class="key-icon">${svgHtml}</div>
        <div class="key-text">
          <span class="key-label">${this.escapeHtml(dispLabel)}</span>
          ${dispSub ? `<span class="key-sub">${this.escapeHtml(dispSub)}</span>` : ""}
        </div>
      </div>
    `;
    return el;
  }

  escapeHtml(str) {
    return String(str || "").replace(/[&<>"']/g, c => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", "\"": "&quot;", "'": "&#39;"
    })[c]);
  }

  updateLiveKeyDom(actionId) {
    const live = this.liveKeyState[actionId];
    if (!live) return;
    document.querySelectorAll(`.keycap[data-action-id="${actionId}"]`).forEach(el => {
      const lbl = el.querySelector(".key-label");
      const sub = el.querySelector(".key-sub");
      const ico = el.querySelector(".key-icon");
      const dot = el.querySelector(".key-live-dot");

      if (lbl && live.label && actionId === "act_001") lbl.textContent = live.label;
      if (sub && live.sub) sub.textContent = live.sub;
      if (ico && live.icon && ICON_LIBRARY[live.icon] && (actionId === "act_001" || actionId === "act_071")) {
        ico.innerHTML = ICON_LIBRARY[live.icon];
      }
      if (dot) {
        if (live.liveColor) {
          dot.style.display = "block";
          dot.style.setProperty("--key-live-color", live.liveColor);
        } else {
          dot.style.display = "none";
        }
      }
    });
  }

  // =========================================================
  // TACTILE TOUCH + LONG PRESS + SMOOTH SWIPE PAGINATION
  // =========================================================
  setupDeckGestures() {
    const vp = document.getElementById("pages-viewport");
    const track = document.getElementById("pages-track");
    if (!vp || !track) return;

    let activeTouch = null;
    let lastTouchMs = 0;

    const getCoords = (e) => {
      if (e.touches && e.touches.length > 0) return { x: e.touches[0].clientX, y: e.touches[0].clientY };
      if (e.changedTouches && e.changedTouches.length > 0) return { x: e.changedTouches[0].clientX, y: e.changedTouches[0].clientY };
      return { x: e.clientX, y: e.clientY };
    };

    const startHandler = (e) => {
      if (e.type.startsWith("touch")) {
        lastTouchMs = Date.now();
      } else if (Date.now() - lastTouchMs < 600) {
        return;
      }
      if (e.type === "mousedown" && e.button !== 0) return;
      const { x, y } = getCoords(e);
      const keyEl = e.target.closest(".keycap");

      if (keyEl) keyEl.classList.add("is-pressed");

      let longPressTimer = null;
      if (keyEl && !keyEl.dataset.special && !this.isFullscreen) {
        const pIdx = parseInt(keyEl.dataset.pageIdx || "0", 10);
        const sIdx = parseInt(keyEl.dataset.slotIdx || "0", 10);
        longPressTimer = setTimeout(() => {
          if (activeTouch && !activeTouch.dragLocked) {
            activeTouch.longPressed = true;
            keyEl.classList.remove("is-pressed");
            this.triggerHaptic("long");
            this.openKeyEditor(pIdx, sIdx);
          }
        }, 480);
      }

      activeTouch = {
        startX: x,
        startY: y,
        lastX: x,
        startTime: Date.now(),
        dragLocked: null, // 'x' | 'y'
        longPressed: false,
        keyEl,
        longPressTimer
      };
    };

    const moveHandler = (e) => {
      if (!e.type.startsWith("touch") && Date.now() - lastTouchMs < 600) return;
      if (!activeTouch) return;
      const { x, y } = getCoords(e);
      const dx = x - activeTouch.startX;
      const dy = y - activeTouch.startY;
      activeTouch.lastX = x;

      if (!activeTouch.dragLocked && (Math.abs(dx) > 10 || Math.abs(dy) > 10)) {
        if (activeTouch.longPressTimer) {
          clearTimeout(activeTouch.longPressTimer);
          activeTouch.longPressTimer = null;
        }
        if (activeTouch.keyEl) {
          activeTouch.keyEl.classList.remove("is-pressed");
        }
        activeTouch.dragLocked = Math.abs(dx) >= Math.abs(dy) * 1.1 ? "x" : "y";
        if (activeTouch.dragLocked === "x") {
          track.classList.add("is-dragging");
        }
      }

      if (activeTouch.dragLocked === "x") {
        if (e.cancelable) e.preventDefault();
        const pagesCount = this.getCurrentPagesArray().length;
        const w = vp.clientWidth || 360;
        let offset = dx;
        if ((this.currentPageIndex === 0 && offset > 0) || (this.currentPageIndex === pagesCount - 1 && offset < 0)) {
          offset *= 0.28; // Physical rubber-band resistance at boundary
        }
        const basePct = -this.currentPageIndex * 100;
        const pxToPct = (offset / w) * 100;
        track.style.transform = `translate3d(${basePct + pxToPct}%, 0, 0)`;
      }
    };

    const endHandler = (e) => {
      if (!e.type.startsWith("touch") && Date.now() - lastTouchMs < 600) return;
      if (!activeTouch) return;
      const t = activeTouch;
      activeTouch = null;

      if (t.longPressTimer) clearTimeout(t.longPressTimer);
      if (t.keyEl) t.keyEl.classList.remove("is-pressed");
      track.classList.remove("is-dragging");

      const { x } = getCoords(e);
      const dx = x - t.startX;
      const dt = Math.max(1, Date.now() - t.startTime);

      if (t.dragLocked === "x") {
        const w = vp.clientWidth || 360;
        const velocity = Math.abs(dx) / dt;
        const pagesCount = this.getCurrentPagesArray().length;
        if ((dx < -w * 0.22 || (dx < -35 && velocity > 0.35)) && this.currentPageIndex < pagesCount - 1) {
          this.goToPage(this.currentPageIndex + 1);
        } else if ((dx > w * 0.22 || (dx > 35 && velocity > 0.35)) && this.currentPageIndex > 0) {
          this.goToPage(this.currentPageIndex - 1);
        } else {
          this.applyTrackTransform(true);
        }
        return;
      }

      if (t.longPressed || t.dragLocked === "y") return;

      // Confirmed crisp Tap!
      if (t.keyEl) {
        this.handleKeyTap(t.keyEl);
      }
    };

    const cancelHandler = () => {
      if (!activeTouch) return;
      if (activeTouch.longPressTimer) clearTimeout(activeTouch.longPressTimer);
      if (activeTouch.keyEl) activeTouch.keyEl.classList.remove("is-pressed");
      activeTouch = null;
      track.classList.remove("is-dragging");
      this.applyTrackTransform(true);
    };

    vp.addEventListener("touchstart", startHandler, { passive: true });
    vp.addEventListener("touchmove", moveHandler, { passive: false });
    vp.addEventListener("touchend", endHandler, { passive: true });
    vp.addEventListener("touchcancel", cancelHandler, { passive: true });

    vp.addEventListener("mousedown", startHandler);
    window.addEventListener("mousemove", moveHandler);
    window.addEventListener("mouseup", endHandler);
  }

  handleKeyTap(keyEl) {
    if (keyEl.dataset.special === "folder_back") {
      this.triggerHaptic("tap");
      this.exitFolder();
      return;
    }

    const pIdx = parseInt(keyEl.dataset.pageIdx || "0", 10);
    const sIdx = parseInt(keyEl.dataset.slotIdx || "0", 10);
    const pages = this.getCurrentPagesArray();
    const keyObj = pages[pIdx]?.keys[sIdx] || null;

    if (this.editMode && !this.isFullscreen) {
      this.triggerHaptic("tap");
      this.openKeyEditor(pIdx, sIdx);
      return;
    }

    if (!keyObj) return;

    if (keyObj.kind === "folder") {
      this.triggerHaptic("tap");
      this.enterFolder(pIdx, sIdx, keyObj);
      return;
    }

    // Flash keycap briefly and dispatch action!
    this.flashKeycap(keyEl);
    this.triggerAction(keyObj.actionId, keyObj.actionData || { id: keyObj.actionId }, keyEl);
  }

  flashKeycap(keyEl) {
    if (!keyEl) return;
    keyEl.classList.remove("is-flashing");
    void keyEl.offsetWidth; // trigger reflow for replay
    keyEl.classList.add("is-flashing");
    setTimeout(() => keyEl.classList.remove("is-flashing"), 260);
  }

  goToPage(idx) {
    const pages = this.getCurrentPagesArray();
    if (pages.length === 0) return;
    const target = Math.max(0, Math.min(pages.length - 1, idx));
    if (target !== this.currentPageIndex) {
      this.triggerHaptic("press");
    }
    this.currentPageIndex = target;
    this.applyTrackTransform(true);

    document.querySelectorAll("#page-dots .page-dot").forEach((d, i) => {
      d.classList.toggle("active", i === target);
    });
    this.updateProfilePillLabel();
  }

  applyTrackTransform(animate = true) {
    const track = document.getElementById("pages-track");
    if (!track) return;
    if (!animate) track.classList.add("is-dragging");
    track.style.transform = `translate3d(${-this.currentPageIndex * 100}%, 0, 0)`;
    if (!animate) {
      void track.offsetHeight;
      track.classList.remove("is-dragging");
    }
  }

  enterFolder(pIdx, sIdx, keyObj) {
    if (!Array.isArray(keyObj.folderPages) || keyObj.folderPages.length === 0) {
      keyObj.folderPages = [{ id: "fp_1", name: keyObj.label || "Dossier", keys: new Array(this.getPageCapacity()).fill(null) }];
      this.saveDeckState();
    }
    this.folderStack.push({
      parentPageIdx: this.currentPageIndex,
      slotIdx: sIdx,
      name: keyObj.label || "Dossier",
      pages: keyObj.folderPages
    });
    this.currentPageIndex = 0;
    this.renderDeck();
    this.applyTrackTransform(false);
  }

  exitFolder() {
    if (this.folderStack.length === 0) return;
    const popped = this.folderStack.pop();
    this.currentPageIndex = popped.parentPageIdx || 0;
    this.renderDeck();
    this.applyTrackTransform(false);
  }

  updateProfilePillLabel() {
    const lbl = document.getElementById("profile-selector-label");
    if (!lbl) return;
    const prof = this.getActiveProfile();
    const pages = this.getCurrentPagesArray();
    if (this.folderStack.length > 0) {
      lbl.textContent = `${this.folderStack[this.folderStack.length - 1].name} • P${this.currentPageIndex + 1}/${pages.length}`;
    } else {
      lbl.textContent = `${prof.name} • P${this.currentPageIndex + 1}/${pages.length}`;
    }
  }

  // =========================================================
  // MODE PLEIN ÉCRAN « PURE DECK » & SAFE EXIT CONTROLS
  // =========================================================
  enterFullscreen() {
    this.switchTab("dashboard");
    if (this.editMode) {
      this.editMode = false;
      document.body.classList.remove("edit-mode");
      const btnE = document.getElementById("btn-edit-mode");
      if (btnE) btnE.classList.remove("active");
    }

    this.isFullscreen = true;
    this.unlockTapTime = 0;
    const container = document.getElementById("app-container");
    const swipeZone = document.getElementById("pure-deck-top-swipe");
    const unlockBtn = document.getElementById("pure-deck-unlock-btn");

    if (container) container.classList.add("pure-deck");
    if (swipeZone) swipeZone.classList.remove("hidden");
    if (unlockBtn) {
      unlockBtn.classList.remove("hidden", "armed");
    }

    this.triggerHaptic("tap");

    try {
      if (window.AndroidBridge && typeof window.AndroidBridge.setFullscreen === "function") {
        window.AndroidBridge.setFullscreen(true);
      } else if (document.documentElement.requestFullscreen) {
        document.documentElement.requestFullscreen().catch(() => {});
      }
    } catch (e) {}

    requestAnimationFrame(() => this.recalculateGridGeometry());
    this.showToast("Pure Deck actif • 2× Quitter en haut à droite ou glisser du haut", "info");
  }

  exitFullscreen() {
    if (!this.isFullscreen) return;
    this.isFullscreen = false;
    this.unlockTapTime = 0;

    const container = document.getElementById("app-container");
    const swipeZone = document.getElementById("pure-deck-top-swipe");
    const unlockBtn = document.getElementById("pure-deck-unlock-btn");

    if (container) container.classList.remove("pure-deck");
    if (swipeZone) swipeZone.classList.add("hidden");
    if (unlockBtn) unlockBtn.classList.add("hidden");

    this.triggerHaptic("tap");

    try {
      if (window.AndroidBridge && typeof window.AndroidBridge.setFullscreen === "function") {
        window.AndroidBridge.setFullscreen(false);
      } else if (document.fullscreenElement && document.exitFullscreen) {
        document.exitFullscreen().catch(() => {});
      }
    } catch (e) {}

    requestAnimationFrame(() => this.recalculateGridGeometry());
  }

  exitFullscreenFromNative() {
    this.exitFullscreen();
  }

  setupPureDeckExitControls() {
    const unlockBtn = document.getElementById("pure-deck-unlock-btn");
    const swipeZone = document.getElementById("pure-deck-top-swipe");

    // 1. Double-tap intentional exit pill in top-right corner
    if (unlockBtn) {
      unlockBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        const now = Date.now();
        if (now - this.unlockTapTime < 1800) {
          this.exitFullscreen();
        } else {
          this.unlockTapTime = now;
          unlockBtn.classList.add("armed");
          this.triggerHaptic("press");
          this.showToast("Appuyez une 2ᵉ fois pour quitter le plein écran", "info");
          setTimeout(() => {
            if (Date.now() - this.unlockTapTime >= 1750) {
              unlockBtn.classList.remove("armed");
            }
          }, 1800);
        }
      });
    }

    // 2. Intentional downward swipe from top edge strip
    if (swipeZone) {
      let edgeStartY = null;
      swipeZone.addEventListener("touchstart", (e) => {
        if (e.touches.length === 1) edgeStartY = e.touches[0].clientY;
      }, { passive: true });
      swipeZone.addEventListener("touchmove", (e) => {
        if (edgeStartY !== null && e.touches.length === 1) {
          if (e.touches[0].clientY - edgeStartY > 65) {
            edgeStartY = null;
            this.exitFullscreen();
          }
        }
      }, { passive: true });
      swipeZone.addEventListener("touchend", () => { edgeStartY = null; }, { passive: true });
    }
  }

  // =========================================================
  // BOTTOM SHEET KEY EDITOR
  // =========================================================
  openKeyEditor(pageIdx, slotIdx) {
    const pages = this.getCurrentPagesArray();
    const page = pages[pageIdx];
    if (!page) return;
    const existing = page.keys[slotIdx];

    this.editingContext = { pageIdx, slotIdx, isNew: !existing };
    this.editorDraft = existing
      ? JSON.parse(JSON.stringify(existing))
      : this.makeKeySlot("", "Nouvelle touche", "", "bolt", "cyan", {}, "action");

    document.getElementById("edit-key-label").value = this.editorDraft.label || "";
    document.getElementById("edit-key-sub").value = this.editorDraft.sub || "";
    document.getElementById("edit-action-browser").classList.add("hidden");
    document.getElementById("edit-action-search").value = "";

    this.setEditorKeyKind(this.editorDraft.kind || "action", false);
    this.renderEditorSwatches();
    this.renderEditorIconGrid();
    this.updateEditorPreview();

    document.getElementById("key-editor-backdrop").classList.remove("hidden");
    const sheet = document.getElementById("key-editor-sheet");
    sheet.classList.remove("hidden");
    sheet.setAttribute("aria-hidden", "false");
  }

  closeKeyEditor() {
    document.getElementById("key-editor-backdrop").classList.add("hidden");
    const sheet = document.getElementById("key-editor-sheet");
    sheet.classList.add("hidden");
    sheet.setAttribute("aria-hidden", "true");
    this.editingContext = null;
    this.editorDraft = null;
  }

  setEditorKeyKind(kind, refreshIcons = true) {
    if (!this.editorDraft) return;
    this.editorDraft.kind = kind;
    document.getElementById("edit-type-action").classList.toggle("active", kind === "action");
    document.getElementById("edit-type-folder").classList.toggle("active", kind === "folder");

    const nameEl = document.getElementById("edit-selected-action-name");
    if (kind === "folder") {
      if (nameEl) nameEl.textContent = "Dossier (ouvre une sous-grille)";
      if (this.editorDraft.icon === "bolt") this.editorDraft.icon = "folder";
      document.getElementById("edit-action-browser").classList.add("hidden");
    } else {
      const catItem = this.catalog.find(c => c.id === this.editorDraft.actionId);
      if (nameEl) nameEl.textContent = catItem ? `${catItem.title} (${catItem.id})` : (this.editorDraft.actionId || "Aucune action sélectionnée");
    }

    if (refreshIcons) this.renderEditorIconGrid();
    this.updateEditorPreview();
  }

  toggleEditorActionSearch() {
    if (!this.editorDraft) return;
    this.setEditorKeyKind("action", false);
    const box = document.getElementById("edit-action-browser");
    box.classList.toggle("hidden");
    if (!box.classList.contains("hidden")) {
      this.renderEditorActionList();
      document.getElementById("edit-action-search").focus();
    }
  }

  renderEditorActionList() {
    const listEl = document.getElementById("edit-action-list");
    const q = (document.getElementById("edit-action-search").value || "").toLowerCase().trim();
    if (!listEl) return;
    listEl.innerHTML = "";

    const matches = this.catalog.filter(c =>
      !q || c.title.toLowerCase().includes(q) || c.category.toLowerCase().includes(q) || c.id.toLowerCase().includes(q)
    ).slice(0, 60);

    matches.forEach(item => {
      const opt = document.createElement("button");
      opt.type = "button";
      opt.className = "editor-action-opt" + (this.editorDraft?.actionId === item.id ? " selected" : "");
      opt.innerHTML = `<span>${this.escapeHtml(item.title)}</span><small>${this.escapeHtml(item.category)}</small>`;
      opt.onclick = () => {
        this.editorDraft.actionId = item.id;
        this.editorDraft.actionData = { ...item };
        const vis = this.guessVisualForAction(item.id, item);
        document.getElementById("edit-key-label").value = vis.label;
        document.getElementById("edit-key-sub").value = vis.sub;
        this.editorDraft.icon = vis.icon;
        this.editorDraft.color = vis.color;
        document.getElementById("edit-selected-action-name").textContent = `${item.title} (${item.id})`;
        document.getElementById("edit-action-browser").classList.add("hidden");
        this.renderEditorSwatches();
        this.renderEditorIconGrid();
        this.updateEditorPreview();
      };
      listEl.appendChild(opt);
    });
  }

  renderEditorSwatches() {
    const wrap = document.getElementById("edit-color-swatches");
    if (!wrap || !this.editorDraft) return;
    wrap.innerHTML = "";
    Object.entries(KEY_THEMES).forEach(([key, theme]) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "swatch-btn" + (this.editorDraft.color === key ? " active" : "");
      btn.style.background = `linear-gradient(135deg, ${theme.top}, ${theme.accent || theme.mid})`;
      btn.title = theme.name;
      btn.onclick = () => {
        this.editorDraft.color = key;
        this.renderEditorSwatches();
        this.updateEditorPreview();
      };
      wrap.appendChild(btn);
    });
  }

  renderEditorIconGrid() {
    const grid = document.getElementById("edit-icon-grid");
    if (!grid || !this.editorDraft) return;
    grid.innerHTML = "";
    Object.entries(ICON_LIBRARY).forEach(([key, svg]) => {
      if (key === "back_folder") return;
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "icon-pick-btn" + (this.editorDraft.icon === key ? " active" : "");
      btn.innerHTML = svg;
      btn.title = key;
      btn.onclick = () => {
        this.editorDraft.icon = key;
        this.renderEditorIconGrid();
        this.updateEditorPreview();
      };
      grid.appendChild(btn);
    });
  }

  updateEditorPreview() {
    if (!this.editorDraft) return;
    const labelVal = document.getElementById("edit-key-label").value;
    const subVal = document.getElementById("edit-key-sub").value;
    this.editorDraft.label = labelVal;
    this.editorDraft.sub = subVal;

    const prev = document.getElementById("editor-key-preview");
    const theme = KEY_THEMES[this.editorDraft.color] || KEY_THEMES.carbon;
    prev.style.setProperty("--key-bg-top", theme.top);
    prev.style.setProperty("--key-bg-mid", theme.mid);
    prev.style.setProperty("--key-bg-bot", theme.bot);
    prev.style.setProperty("--key-icon-color", theme.icon);

    document.getElementById("preview-icon").innerHTML = ICON_LIBRARY[this.editorDraft.icon] || ICON_LIBRARY.bolt;
    document.getElementById("preview-label").textContent = labelVal || "Touche";
    document.getElementById("preview-sub").textContent = subVal || "";
  }

  moveEditedKey(delta) {
    if (!this.editingContext) return;
    const pages = this.getCurrentPagesArray();
    const { pageIdx, slotIdx } = this.editingContext;
    const page = pages[pageIdx];
    if (!page) return;
    const minIdx = (this.folderStack.length > 0 && pageIdx === 0) ? 1 : 0;
    const targetIdx = slotIdx + delta;
    if (targetIdx < minIdx || targetIdx >= page.keys.length) return;

    const temp = page.keys[targetIdx];
    page.keys[targetIdx] = page.keys[slotIdx];
    page.keys[slotIdx] = temp;
    this.editingContext.slotIdx = targetIdx;
    this.saveDeckState();
    this.renderDeck();
    this.triggerHaptic("press");
  }

  clearEditedKey() {
    if (!this.editingContext) return;
    const pages = this.getCurrentPagesArray();
    const { pageIdx, slotIdx } = this.editingContext;
    const removed = pages[pageIdx].keys[slotIdx];
    pages[pageIdx].keys[slotIdx] = null;
    if (removed && removed.actionId && this.favorites.includes(removed.actionId)) {
      const stillUsed = this.getActiveProfile().pages.some(pg =>
        pg.keys.some(k => k && k.actionId === removed.actionId)
      );
      if (!stillUsed) {
        this.favorites = this.favorites.filter(id => id !== removed.actionId);
        this.saveFavorites();
        this.filterCatalog();
      }
    }
    this.saveDeckState();
    this.renderDeck();
    this.closeKeyEditor();
    this.showToast("Touche vidée", "info");
  }

  saveKeyEditor() {
    if (!this.editingContext || !this.editorDraft) return;
    this.editorDraft.label = (document.getElementById("edit-key-label").value || "").trim() || "Touche";
    this.editorDraft.sub = (document.getElementById("edit-key-sub").value || "").trim();

    if (this.editorDraft.kind === "action" && !this.editorDraft.actionId) {
      this.showToast("Sélectionnez d'abord une action", "warning");
      return;
    }

    if (this.editorDraft.kind === "folder" && !Array.isArray(this.editorDraft.folderPages)) {
      this.editorDraft.folderPages = [
        { id: "fp_" + Date.now(), name: this.editorDraft.label, keys: new Array(this.getPageCapacity()).fill(null) }
      ];
    }

    const pages = this.getCurrentPagesArray();
    pages[this.editingContext.pageIdx].keys[this.editingContext.slotIdx] = this.editorDraft;
    this.saveDeckState();
    this.renderDeck();
    this.closeKeyEditor();
    this.triggerHaptic("tap");
    this.showToast("Touche enregistrée !", "success");
  }

  // =========================================================
  // PROFILE & PAGE MANAGER BOTTOM SHEET
  // =========================================================
  openProfileSheet() {
    this.renderProfileSheet();
    document.getElementById("profile-sheet-backdrop").classList.remove("hidden");
    const sheet = document.getElementById("profile-sheet");
    sheet.classList.remove("hidden");
    sheet.setAttribute("aria-hidden", "false");
  }

  closeProfileSheet() {
    document.getElementById("profile-sheet-backdrop").classList.add("hidden");
    const sheet = document.getElementById("profile-sheet");
    sheet.classList.add("hidden");
    sheet.setAttribute("aria-hidden", "true");
  }

  renderProfileSheet() {
    const profList = document.getElementById("profile-list");
    const pagesList = document.getElementById("profile-pages-list");
    if (!profList || !pagesList) return;

    const activeProf = this.getActiveProfile();
    profList.innerHTML = "";
    this.deckState.profiles.forEach(prof => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "profile-chip-item" + (prof.id === activeProf.id ? " active" : "");
      btn.textContent = prof.name;
      btn.onclick = () => {
        this.deckState.activeProfileId = prof.id;
        this.folderStack = [];
        this.currentPageIndex = 0;
        this.saveDeckState();
        this.renderDeck();
        this.renderProfileSheet();
      };
      profList.appendChild(btn);
    });

    const pages = this.getCurrentPagesArray();
    pagesList.innerHTML = "";
    pages.forEach((pg, idx) => {
      const row = document.createElement("div");
      row.className = "page-manage-row" + (idx === this.currentPageIndex ? " active" : "");
      const nameSpan = document.createElement("span");
      nameSpan.className = "page-manage-name";
      nameSpan.textContent = `${pg.name || "Page " + (idx + 1)} (${pg.keys.filter(Boolean).length} touches)`;
      nameSpan.onclick = () => {
        this.goToPage(idx);
        this.closeProfileSheet();
      };

      const actDiv = document.createElement("div");
      actDiv.className = "page-manage-actions";
      if (pages.length > 1) {
        const delBtn = document.createElement("button");
        delBtn.type = "button";
        delBtn.className = "btn-tiny";
        delBtn.textContent = "Suppr.";
        delBtn.onclick = () => {
          pages.splice(idx, 1);
          if (this.currentPageIndex >= pages.length) this.currentPageIndex = pages.length - 1;
          this.saveDeckState();
          this.renderDeck();
          this.renderProfileSheet();
        };
        actDiv.appendChild(delBtn);
      }

      row.appendChild(nameSpan);
      row.appendChild(actDiv);
      pagesList.appendChild(row);
    });

    document.getElementById("density-12").classList.toggle("active", this.deckState.layoutPreset !== "3x5");
    document.getElementById("density-15").classList.toggle("active", this.deckState.layoutPreset === "3x5");
  }

  createNewProfile() {
    const inp = document.getElementById("new-profile-name");
    const name = (inp ? inp.value : "").trim();
    if (!name) return;
    const newProf = {
      id: "prof_" + Date.now(),
      name,
      pages: [{ id: "page_1", name: "Page 1", keys: new Array(this.getPageCapacity()).fill(null) }]
    };
    this.deckState.profiles.push(newProf);
    this.deckState.activeProfileId = newProf.id;
    this.folderStack = [];
    this.currentPageIndex = 0;
    if (inp) inp.value = "";
    this.saveDeckState();
    this.renderDeck();
    this.renderProfileSheet();
    this.showToast(`Profil "${name}" créé !`, "success");
  }

  addPageAndSwitch() {
    const pages = this.getCurrentPagesArray();
    pages.push({
      id: "page_" + Date.now(),
      name: "Page " + (pages.length + 1),
      keys: new Array(this.getPageCapacity()).fill(null)
    });
    this.saveDeckState();
    this.renderDeck();
    this.goToPage(pages.length - 1);
    if (!document.getElementById("profile-sheet").classList.contains("hidden")) {
      this.renderProfileSheet();
    }
    this.showToast(`Page ${pages.length} ajoutée`, "success");
  }

  setGridLayoutPreset(preset) {
    this.deckState.layoutPreset = preset === "3x5" ? "3x5" : "3x4";
    this.saveDeckState();
    this.renderDeck();
    this.renderProfileSheet();
    this.showToast(preset === "3x5" ? "Grille MK.2 (15 touches)" : "Grille Standard (12 touches)", "info");
  }

  // =========================================================
  // WEBSOCKET CONNECTION & ANTI-BOUNCE EPOCH LOGIC (PRESERVED)
  // =========================================================
  connectWebSocket() {
    this.connectionEpoch++;
    const thisEpoch = this.connectionEpoch;

    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer);
      this.reconnectTimer = null;
    }
    if (this.connectTimeout) {
      clearTimeout(this.connectTimeout);
      this.connectTimeout = null;
    }

    if (this.ws) {
      this.ws.onopen = null;
      this.ws.onmessage = null;
      this.ws.onclose = null;
      this.ws.onerror = null;
      try {
        this.ws.close();
      } catch (e) {}
      this.ws = null;
    }

    if (!this.serverIp) {
      this.setConnectionState("unconfigured", "Non configuré");
      return;
    }

    const wsUrl = `ws://${this.serverIp}:${this.serverPort}/ws`;
    this.setConnectionState("connecting", "Connexion…", true);
    this.showConfigStatus("info", `Tentative de connexion vers ${this.serverIp}:${this.serverPort}...`);

    try {
      const socket = new WebSocket(wsUrl);
      this.ws = socket;

      this.connectTimeout = setTimeout(() => {
        if (this.connectionEpoch === thisEpoch && !this.isConnected && socket.readyState === WebSocket.CONNECTING) {
          try { socket.close(); } catch (e) {}
          this.setConnectionState("disconnected", "PC inaccessible");
          this.showConfigStatus("error", `Le PC (${this.serverIp}:${this.serverPort}) ne répond pas. Vérifiez que le compagnon est actif sur votre PC et que les deux appareils sont sur le même réseau Wi-Fi.`);
          this.scheduleReconnect();
        }
      }, 5000);

      socket.onopen = () => {
        if (this.connectTimeout) {
          clearTimeout(this.connectTimeout);
          this.connectTimeout = null;
        }
        if (this.connectionEpoch !== thisEpoch) {
          socket.close();
          return;
        }

        this.setConnectionState("authenticating", "Vérification…");
        socket.send(JSON.stringify({
          type: "auth",
          secret: this.serverSecret,
          device_id: "android_remote"
        }));
      };

      socket.onmessage = (event) => {
        if (this.connectionEpoch !== thisEpoch) return;
        try {
          const msg = JSON.parse(event.data);
          this.handleServerMessage(msg, thisEpoch);
        } catch (e) {
          console.error("Erreur parsing message serveur:", e);
        }
      };

      socket.onclose = () => {
        if (this.connectionEpoch !== thisEpoch) return;
        this.isConnected = false;

        if (this.authFailed) {
          this.setConnectionState("auth_error", "Code refusé");
          this.showConfigStatus("error", "Le code d'appairage a été refusé par le PC. Vérifiez le code ou le QR code.");
        } else {
          this.setConnectionState("disconnected", "Déconnecté");
          this.showConfigStatus("error", "Connexion au PC fermée. Reconnexion automatique...");
          this.scheduleReconnect();
        }
      };

      socket.onerror = () => {
        if (this.connectionEpoch !== thisEpoch) return;
        this.isConnected = false;
        if (!this.authFailed) {
          this.setConnectionState("disconnected", "Erreur réseau");
        }
      };
    } catch (e) {
      if (this.connectionEpoch !== thisEpoch) return;
      this.setConnectionState("disconnected", "Erreur");
      this.scheduleReconnect();
    }
  }

  scheduleReconnect() {
    if (this.reconnectTimer) clearTimeout(this.reconnectTimer);
    if (this.authFailed) return;
    this._reconnectAttempts = (this._reconnectAttempts || 0) + 1;

    // Si l'IP précédente ne répond plus (ex. changement DHCP ou PC différent), relancer la détection native discrètement
    if (!this.isSettingsDirty && this._reconnectAttempts % 3 === 0 && window.AndroidBridge && typeof window.AndroidBridge.discoverPcAsync === "function") {
      this._discoverySilent = true;
      window.AndroidBridge.discoverPcAsync(parseInt(this.serverPort || "8765", 10) || 8765);
    }

    this.reconnectTimer = setTimeout(() => this.connectWebSocket(), 3000);
  }

  setConnectionState(stateKey, label) {
    const pill = document.getElementById("conn-pill");
    const txt = document.getElementById("conn-text");
    const banner = document.getElementById("offline-banner");
    const buildComp = document.getElementById("build-companion-info");

    if (txt) txt.textContent = label;

    if (stateKey === "connected") {
      this.isConnected = true;
      this._reconnectAttempts = 0;
      if (pill) pill.className = "badge-connected";
      if (banner) banner.classList.add("hidden");
      if (buildComp) buildComp.textContent = `Connecté (${this.pcName})`;
    } else if (stateKey === "connecting" || stateKey === "authenticating") {
      this.isConnected = false;
      if (pill) pill.className = "badge-connecting";
      if (banner) banner.classList.add("hidden");
    } else if (stateKey === "auth_error") {
      this.isConnected = false;
      if (pill) pill.className = "badge-auth-error";
      if (banner) banner.classList.add("hidden");
      if (buildComp) buildComp.textContent = "Code refusé";
      this.resetLiveGauges();
    } else {
      this.isConnected = false;
      if (pill) pill.className = "badge-disconnected";
      if (banner) banner.classList.remove("hidden");
      if (buildComp) buildComp.textContent = "Non connecté";
      this.resetLiveGauges();
    }
  }

  resetLiveGauges() {
    const cpuP = document.getElementById("cpu-percent");
    const gpuP = document.getElementById("gpu-percent");
    const cpuB = document.getElementById("cpu-bar");
    const gpuB = document.getElementById("gpu-bar");
    if (cpuP) cpuP.textContent = "--";
    if (gpuP) gpuP.textContent = "--";
    if (cpuB) cpuB.style.width = "0%";
    if (gpuB) gpuB.style.width = "0%";
  }

  handleServerMessage(msg, epoch) {
    if (this.connectionEpoch !== epoch) return;

    if (msg.type === "auth_ok") {
      this.authFailed = false;
      this.pcName = msg.pc_name || "PC Windows";
      const nameDisp = document.getElementById("pc-name-display");
      if (nameDisp) nameDisp.textContent = this.pcName;

      this.setConnectionState("connected", this.pcName);
      this.showConfigStatus("success", `Connecté avec succès au PC (${this.pcName}) !`);
      this.showToast("Connecté à " + this.pcName, "success");

      if (msg.catalog && Array.isArray(msg.catalog) && msg.catalog.length > 0) {
        this.catalog = msg.catalog;
        const cnt = document.getElementById("cat-count");
        if (cnt) cnt.textContent = this.catalog.length;
        this.syncCatalogDetailsIntoKeys();
        this.renderCatalog();
      } else {
        this.loadCatalog();
      }
    } else if (msg.type === "auth_err") {
      this.authFailed = true;
      this.setConnectionState("auth_error", "Code refusé");
      this.showConfigStatus("error", msg.message || "Code secret incorrect. Veuillez vérifier les paramètres sur le PC.");
      this.showToast("Échec : code secret invalide", "error");
    } else if (msg.type === "telemetry") {
      this.updateTelemetry(msg);
    } else if (msg.type === "action_result") {
      this.handleActionResult(msg);
    }
  }

  // =========================================================
  // ACTION DISPATCH & DYNAMIC KEY FEEDBACK (PRESERVED)
  // =========================================================
  triggerAction(actionId, actionData = {}, sourceKeyEl = null) {
    const now = Date.now();
    if (!this._lastActionTimes) this._lastActionTimes = {};
    if (this._lastActionTimes[actionId] && (now - this._lastActionTimes[actionId] < 350)) {
      return;
    }
    this._lastActionTimes[actionId] = now;

    this.triggerHaptic("tap");
    if (sourceKeyEl) this.flashKeycap(sourceKeyEl);

    if (!this.isConnected || !this.ws || this.ws.readyState !== WebSocket.OPEN) {
      this.showToast("Non connecté au PC !", "error");
      return;
    }

    const reqId = "req_" + Date.now();
    const payload = {
      type: "action",
      action_id: actionId,
      action_data: actionData,
      req_id: reqId,
      timestamp: Date.now() / 1000
    };

    this.ws.send(JSON.stringify(payload));
  }

  handleActionResult(msg) {
    const res = msg.result || {};
    const success = res.success !== false;

    if (success) {
      this.showToast(res.message || "Action exécutée", "success");
    } else if (res.guide_required) {
      this.showToast(res.message || "Configuration requise", "warning");
    } else {
      this.showToast(res.message || "Échec de l'action", "error");
    }

    // Pulse matching keycaps green/red briefly
    if (msg.action_id) {
      const cls = success ? "is-result-ok" : "is-result-err";
      document.querySelectorAll(`.keycap[data-action-id="${msg.action_id}"]`).forEach(el => {
        el.classList.add(cls);
        setTimeout(() => el.classList.remove(cls), 420);
      });
    }

    if (msg.action_id === "act_001") {
      const s = this.liveKeyState.act_001;
      if (res.label) s.label = res.label;
      if (res.title) s.sub = res.app ? `${res.app}: ${res.title}` : res.title;
      else if (res.status === "STOPPED") s.sub = "Aucun média";
      s.icon = res.status === "PLAYING" ? "pause" : "play";
      s.liveColor = res.status === "PLAYING" ? "#10B981" : (res.status === "PAUSED" ? "#F59E0B" : "");
      this.updateLiveKeyDom("act_001");
    } else if (msg.action_id === "act_002") {
      const s = this.liveKeyState.act_002;
      if (res.status === "absent") s.sub = "Non installé";
      else if (res.status === "brought_to_front") s.sub = "Premier plan";
      else if (res.status === "launched") s.sub = "Lancé";
      else s.sub = "Actif";
      s.liveColor = res.status === "absent" ? "#EF4444" : "#1DB954";
      this.updateLiveKeyDom("act_002");
      setTimeout(() => {
        s.sub = "Ouvrir / Focus";
        this.updateLiveKeyDom("act_002");
      }, 3000);
    } else if (msg.action_id === "act_071") {
      const s = this.liveKeyState.act_071;
      if (res.status === "not_running") {
        s.sub = "Discord fermé";
        s.icon = "mic";
        s.liveColor = "#F59E0B";
      } else if (res.is_muted !== undefined) {
        s.sub = res.is_muted ? "Micro Coupé" : "Micro Actif";
        s.icon = res.is_muted ? "mic_off" : "mic";
        s.liveColor = res.is_muted ? "#EF4444" : "#10B981";
      } else {
        s.sub = "Raccourci envoyé";
      }
      this.updateLiveKeyDom("act_071");
    } else if (msg.action_id === "act_101") {
      const s = this.liveKeyState.act_101;
      s.sub = "Basculé";
      this.updateLiveKeyDom("act_101");
      setTimeout(() => {
        s.sub = "Win + D";
        this.updateLiveKeyDom("act_101");
      }, 2000);
    }
  }

  // =========================================================
  // TELEMETRY & HARDWARE MONITORS (PRESERVED)
  // =========================================================
  updateTelemetry(data) {
    this.latestStats = data;

    if (data.cpu && data.cpu.available) {
      const val = typeof data.cpu.percent === "number" ? data.cpu.percent : 0;
      const cpuP = document.getElementById("cpu-percent");
      const cpuB = document.getElementById("cpu-bar");
      const cpuN = document.getElementById("cpu-name");
      const cpuC = document.getElementById("cpu-core-info");
      if (cpuP) cpuP.textContent = val.toFixed(1);
      if (cpuB) cpuB.style.width = Math.min(100, Math.max(0, val)) + "%";
      if (cpuN && data.cpu.name) {
        const cleanName = data.cpu.name.replace(/Intel\(R\)\s*Core\(TM\)\s*/i, "").replace(/\s*CPU\s*@.*$/i, "").trim();
        cpuN.textContent = cleanName || "Core i7";
      }
      if (cpuC && data.cpu.cores) {
        cpuC.textContent = `${data.cpu.cores}C / ${data.cpu.threads}T`;
      }
    }

    let gpu = data.gpu_active;
    if (data.gpus && data.gpus.length > 0) {
      const found = data.gpus.find(g => g.id === this.preferredGpu);
      if (found) gpu = found;
    }

    if (gpu && gpu.available) {
      const gval = typeof gpu.percent === "number" ? gpu.percent : 0;
      const gpuP = document.getElementById("gpu-percent");
      const gpuB = document.getElementById("gpu-bar");
      const gpuN = document.getElementById("gpu-name");
      const gpuV = document.getElementById("gpu-vram");
      const gpuToggleLabel = document.getElementById("gpu-toggle-label");

      if (gpuP) gpuP.textContent = gval.toFixed(1);
      if (gpuB) gpuB.style.width = Math.min(100, Math.max(0, gval)) + "%";

      const isDedicated = gpu.id === "dedicated";
      const cleanGpuBadge = (rawName) => {
        if (!rawName) return isDedicated ? "GPU 1" : "GPU 2";
        const l = rawName.toLowerCase();
        if (l.includes("nvidia")) return "NVIDIA";
        if (l.includes("amd") || l.includes("radeon")) return "AMD";
        if (l.includes("intel")) return "Intel";
        return isDedicated ? "GPU Dédié" : "GPU Intégré";
      };

      if (gpuToggleLabel) gpuToggleLabel.textContent = cleanGpuBadge(gpu.name);
      if (gpuN) gpuN.textContent = gpu.name || (isDedicated ? "GPU Dédiée" : "GPU Intégrée");
      if (gpuV) {
        if (gpu.vram_used_mb !== undefined && gpu.vram_total_mb) {
          gpuV.textContent = `${gpu.vram_used_mb}/${gpu.vram_total_mb} Mo`;
        } else {
          gpuV.textContent = gpu.status_label || (isDedicated ? "Dédiée" : "Intégrée");
        }
      }
    }

    if (data.media && data.media.title) {
      const appName = data.media.app ? `${data.media.app}: ` : "";
      this.liveKeyState.act_001.sub = appName + data.media.title;
      this.updateLiveKeyDom("act_001");
    }
  }

  togglePreferredGpu() {
    this.preferredGpu = this.preferredGpu === "dedicated" ? "integrated" : "dedicated";
    localStorage.setItem("sd_pref_gpu", this.preferredGpu);
    const matching = (this.latestStats?.gpus || []).find(g => g.id === this.preferredGpu);
    const displayName = matching?.name || (this.preferredGpu === "dedicated" ? "GPU Dédiée" : "GPU Intégrée");
    const lbl = document.getElementById("gpu-toggle-label");
    if (lbl) {
      const l = displayName.toLowerCase();
      lbl.textContent = l.includes("nvidia") ? "NVIDIA" : (l.includes("amd") || l.includes("radeon") ? "AMD" : (l.includes("intel") ? "Intel" : (this.preferredGpu === "dedicated" ? "GPU 1" : "GPU 2")));
    }
    this.updatePreferredSelects();
    this.showToast(`Affichage GPU : ${displayName}`, "info");
    if (this.isConnected && this.ws) {
      this.ws.send(JSON.stringify({
        type: "action",
        action_data: { action: "set_preferred_gpu", gpu: this.preferredGpu }
      }));
    }
  }

  updatePreferredBrowser() {
    const sel = document.getElementById("cfg-browser");
    if (!sel) return;
    this.preferredBrowser = sel.value;
    localStorage.setItem("sd_pref_browser", this.preferredBrowser);
    if (this.isConnected && this.ws) {
      this.ws.send(JSON.stringify({
        type: "action",
        action_data: { action: "set_preferred_browser", browser: this.preferredBrowser }
      }));
    }
    this.showToast(`Navigateur prioritaire : ${this.preferredBrowser}`, "info");
  }

  updatePreferredGpu() {
    const sel = document.getElementById("cfg-gpu");
    if (!sel) return;
    this.preferredGpu = sel.value;
    localStorage.setItem("sd_pref_gpu", this.preferredGpu);
    if (this.isConnected && this.ws) {
      this.ws.send(JSON.stringify({
        type: "action",
        action_data: { action: "set_preferred_gpu", gpu: this.preferredGpu }
      }));
    }
  }

  // =========================================================
  // CATALOG & FAVORITES <-> DECK SYNCHRONIZATION (PRESERVED)
  // =========================================================
  async loadCatalog() {
    let loaded = false;
    if (this.serverIp && this.serverPort) {
      try {
        const resp = await fetch(`http://${this.serverIp}:${this.serverPort}/api/catalog`);
        if (resp.ok) {
          this.catalog = await resp.json();
          loaded = true;
        }
      } catch (e) {}
    }

    if (!loaded || this.catalog.length === 0) {
      try {
        const localResp = await fetch("actions_catalog.json");
        if (localResp.ok) {
          this.catalog = await localResp.json();
        }
      } catch (e) {}
    }

    const cnt = document.getElementById("cat-count");
    if (cnt) cnt.textContent = this.catalog.length;
    this.syncCatalogDetailsIntoKeys();
    this.renderCatalog();
  }

  renderCatalog(filterCategory = null, searchQuery = "") {
    const grid = document.getElementById("catalog-cards-grid");
    if (!grid) return;
    grid.innerHTML = "";

    const catsContainer = document.getElementById("catalog-categories");
    if (catsContainer && catsContainer.children.length === 0) {
      const cats = [
        { id: "all", label: "Tous (325)" },
        { id: "multimedia", label: "Multimédia" },
        { id: "audio", label: "Audio" },
        { id: "discord", label: "Discord" },
        { id: "windows", label: "Fenêtres" },
        { id: "screenshots", label: "Captures" },
        { id: "apps", label: "Applications" },
        { id: "folders", label: "Dossiers" },
        { id: "navigation", label: "Web" },
        { id: "productivity", label: "Productivité" },
        { id: "system", label: "Système" }
      ];
      cats.forEach((cat, idx) => {
        const chip = document.createElement("button");
        chip.type = "button";
        chip.className = "chip" + (idx === 0 ? " active" : "");
        chip.dataset.cat = cat.id;
        chip.textContent = cat.label;
        chip.onclick = () => {
          document.querySelectorAll(".chip").forEach(c => c.classList.remove("active"));
          chip.classList.add("active");
          this.renderCatalog(cat.id === "all" ? null : cat.id, document.getElementById("catalog-search").value);
        };
        catsContainer.appendChild(chip);
      });
    }

    const filtered = this.catalog.filter(item => {
      const matchCat = !filterCategory || item.category === filterCategory;
      const q = (searchQuery || "").toLowerCase();
      const matchSearch = !q || item.title.toLowerCase().includes(q) || item.description.toLowerCase().includes(q);
      return matchCat && matchSearch;
    });

    filtered.forEach(item => {
      const isFav = this.favorites.includes(item.id);
      const card = document.createElement("div");
      card.className = "cat-item-card";
      card.innerHTML = `
        <div class="cat-item-header">
          <span class="cat-item-title">${this.escapeHtml(item.title)}</span>
        </div>
        <div class="cat-item-desc">${this.escapeHtml(item.description)}</div>
        <div class="cat-item-footer">
          <button type="button" class="btn-card-action">Exécuter</button>
          <button type="button" class="btn-card-pin ${isFav ? "pinned" : ""}">${isFav ? "★ Épinglé" : "+ Épingler"}</button>
        </div>
      `;
      card.querySelector(".btn-card-action").onclick = () => this.triggerAction(item.id, item);
      card.querySelector(".btn-card-pin").onclick = () => this.toggleFavorite(item.id);
      grid.appendChild(card);
    });
  }

  filterCatalog() {
    const qIn = document.getElementById("catalog-search");
    const q = qIn ? qIn.value : "";
    const activeChip = document.querySelector(".chip.active");
    const cat = activeChip ? activeChip.dataset.cat : "all";
    this.renderCatalog(cat === "all" ? null : cat, q);
  }

  toggleFavorite(actId) {
    const pages = this.getActiveProfile().pages;
    if (this.favorites.includes(actId)) {
      this.favorites = this.favorites.filter(id => id !== actId);
      // Remove matching non-core key from active profile
      pages.forEach(pg => {
        for (let i = 0; i < pg.keys.length; i++) {
          if (pg.keys[i] && pg.keys[i].actionId === actId) {
            pg.keys[i] = null;
          }
        }
      });
      this.showToast("Retiré du Deck et des favoris", "info");
    } else {
      this.favorites.push(actId);
      const newKey = this.buildDefaultKeyForActionId(actId);
      // Place into first open slot across pages, or append a new page
      let placed = false;
      for (const pg of pages) {
        const emptyIdx = pg.keys.findIndex(k => k === null);
        if (emptyIdx !== -1) {
          pg.keys[emptyIdx] = newKey;
          placed = true;
          break;
        }
      }
      if (!placed) {
        const cap = this.getPageCapacity();
        const keys = new Array(cap).fill(null);
        keys[0] = newKey;
        pages.push({ id: "page_" + Date.now(), name: "Page " + (pages.length + 1), keys });
      }
      this.showToast("Épinglé sur votre Deck !", "success");
    }
    this.saveFavorites();
    this.saveDeckState();
    this.renderDeck();
    this.filterCatalog();
  }

  saveFavorites() {
    localStorage.setItem("sd_favorites", JSON.stringify(this.favorites));
  }

  toggleEditMode() {
    this.editMode = !this.editMode;
    document.body.classList.toggle("edit-mode", this.editMode);
    const btn = document.getElementById("btn-edit-mode");
    const addPageBtn = document.getElementById("btn-add-page-inline");
    if (btn) {
      btn.classList.toggle("active", this.editMode);
      const lbl = btn.querySelector(".pill-label");
      if (lbl) lbl.textContent = this.editMode ? "Terminé" : "Édition";
    }
    if (addPageBtn) addPageBtn.classList.toggle("hidden", !this.editMode);

    this.triggerHaptic("tap");
    if (this.editMode) {
      this.showToast("Mode Édition : touchez une touche pour personnaliser", "info");
    } else {
      this.saveDeckState();
      this.showToast("Disposition sauvegardée", "success");
    }
  }

  // =========================================================
  // SETTINGS, PAIRING & NAVIGATION (PRESERVED)
  // =========================================================
  openSettingsTab() {
    this.switchTab("settings");
    const ipIn = document.getElementById("cfg-ip");
    if (ipIn && !this.isConnected) ipIn.focus();
  }

  switchTab(tabName) {
    document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
    document.querySelectorAll(".view-section").forEach(v => v.classList.remove("active"));

    const tb = document.getElementById("tab-" + tabName);
    const vw = document.getElementById("view-" + tabName);
    if (tb) tb.classList.add("active");
    if (vw) {
      vw.classList.add("active");
      vw.scrollTop = 0;
    }

    if (tabName === "dashboard") {
      requestAnimationFrame(() => this.recalculateGridGeometry());
    }
  }

  onInputFocus() {
    this.isSettingsDirty = true;
  }

  onInputChanged() {
    this.isSettingsDirty = true;
    this.showConfigStatus("info", "Modifications non enregistrées.");
  }

  populateConfigInputs(force = false) {
    if (!this.isSettingsDirty || force) {
      const ipIn = document.getElementById("cfg-ip");
      const portIn = document.getElementById("cfg-port");
      const secIn = document.getElementById("cfg-secret");
      if (ipIn) ipIn.value = this.serverIp;
      if (portIn) portIn.value = this.serverPort;
      if (secIn) secIn.value = this.serverSecret;
      this.isSettingsDirty = false;
    }
  }

  async pasteSecret() {
    try {
      let text = "";
      if (navigator.clipboard && navigator.clipboard.readText) {
        text = await navigator.clipboard.readText();
      } else {
        text = prompt("Collez votre code secret ici :") || "";
      }
      text = text.trim();
      if (text) {
        const secIn = document.getElementById("cfg-secret");
        if (secIn) {
          secIn.value = text;
          secIn.focus();
          this.onInputChanged();
          this.showToast("Code collé !", "success");
        }
      }
    } catch (e) {
      const manual = prompt("Collez le code d'appairage ici :") || "";
      if (manual.trim()) {
        const secIn = document.getElementById("cfg-secret");
        if (secIn) {
          secIn.value = manual.trim();
          this.onInputChanged();
        }
      }
    }
  }

  onNativeDiscoveryResult(rawJson) {
    const silent = this._discoverySilent;
    this._discoverySilent = false;
    if (rawJson) {
      try {
        const data = typeof rawJson === "string" ? JSON.parse(rawJson) : rawJson;
        if (data && data.ip) {
          this.serverIp = data.ip;
          if (data.port) this.serverPort = String(data.port);
          if (data.pin && !localStorage.getItem("sd_secret")) {
            this.serverSecret = data.pin;
          } else if (!this.serverSecret) {
            this.serverSecret = data.pin || "1234";
          }
          this.saveConfig();
          this.populateConfigInputs(true);
          this.showConfigStatus("success", `PC trouvé : ${data.pc_name || "PC Windows"} (${this.serverIp}) ! Connexion...`);
          this.showToast(`PC trouvé : ${data.pc_name || "PC Windows"} !`, "success");
          this.connectWebSocket();
          return;
        }
      } catch (e) {}
    }

    if (!this.isConnected) {
      this.setConnectionState("disconnected", "PC non détecté");
      this.showConfigStatus("error", "Aucun compagnon trouvé automatiquement sur ce Wi-Fi. Vérifiez que le compagnon PC est lancé et que vous avez autorisé le pare-feu Windows, ou entrez l'IP manuellement.");
      if (!silent) this.showToast("PC introuvable sur le Wi-Fi", "error");
    }
  }

  async autoDiscoverPC(silent = false) {
    this._discoverySilent = !!silent;
    if (!silent) this.showToast("Recherche du PC sur le Wi-Fi…", "info");
    this.showConfigStatus("info", "Recherche automatique du compagnon sur votre réseau Wi-Fi...");

    const port = parseInt(this.serverPort || "8765", 10) || 8765;

    // 1. Sur Android : broadcast UDP 8766 + scan natif du sous-réseau réel /24 du téléphone
    if (window.AndroidBridge && typeof window.AndroidBridge.discoverPcAsync === "function") {
      window.AndroidBridge.discoverPcAsync(port);
      return;
    }

    // 2. Fallback navigateur / Web : sondes parallèles rapides
    const candidates = [
      this.serverIp,
      window.location.hostname,
      "127.0.0.1",
      "192.168.1.5", "192.168.1.10", "192.168.1.15", "192.168.1.20",
      "192.168.0.10", "192.168.0.15", "192.168.0.5"
    ].filter(Boolean);
    const uniqueCandidates = [...new Set(candidates)];

    const probe = async (ip) => {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 1100);
      try {
        const resp = await fetch(`http://${ip}:${port}/api/info`, { signal: controller.signal });
        clearTimeout(timeoutId);
        if (resp.ok) {
          const data = await resp.json();
          if (data && data.app_name) {
            data.ip = data.ip || ip;
            return data;
          }
        }
      } catch (e) {
        clearTimeout(timeoutId);
      }
      return null;
    };

    const results = await Promise.all(uniqueCandidates.map(ip => probe(ip)));
    const found = results.find(Boolean);
    this.onNativeDiscoveryResult(found || null);
  }

  saveAndConnect() {
    const ipIn = document.getElementById("cfg-ip");
    const portIn = document.getElementById("cfg-port");
    const secIn = document.getElementById("cfg-secret");

    const newIp = ipIn ? ipIn.value.trim() : "";
    const newPort = portIn ? portIn.value.trim() || "8765" : "8765";
    const newSecret = secIn ? secIn.value.trim() : "";

    if (!newIp) {
      this.showConfigStatus("error", "Veuillez entrer une adresse IP valide (ex: 192.168.1.5).");
      return;
    }
    if (!newSecret) {
      this.showConfigStatus("error", "Veuillez entrer le code secret affiché sur votre PC.");
      return;
    }

    this.serverIp = newIp;
    this.serverPort = newPort;
    this.serverSecret = newSecret;
    this.saveConfig();

    this.isSettingsDirty = false;
    this.authFailed = false;

    this.showConfigStatus("info", `Enregistré. Connexion en cours vers ${this.serverIp}:${this.serverPort}...`);
    this.connectWebSocket();
    this.showToast("Connexion en cours…", "info");
  }

  saveConfig() {
    localStorage.setItem("sd_ip", this.serverIp);
    localStorage.setItem("sd_port", this.serverPort);
    localStorage.setItem("sd_secret", this.serverSecret);
  }

  showConfigStatus(type, message) {
    const box = document.getElementById("cfg-status-message");
    if (!box) return;
    box.className = `cfg-status-box ${type}`;
    box.textContent = message;
    box.classList.remove("hidden");
  }

  showToast(text, type = "info") {
    const t = document.getElementById("toast");
    if (!t) return;
    if (this.toastTimeout) clearTimeout(this.toastTimeout);
    t.textContent = text;
    t.className = `toast toast-${type}`;
    t.classList.remove("hidden");
    this.toastTimeout = setTimeout(() => t.classList.add("hidden"), 2600);
  }

  // =========================================================
  // CPU/GPU HISTORY CHART MODAL (PRESERVED)
  // =========================================================
  showMiniHistory(sensorType) {
    const modal = document.getElementById("history-modal");
    if (!modal) return;
    modal.classList.remove("hidden");

    const title = document.getElementById("modal-history-title");
    const sub = document.getElementById("modal-history-device");
    const canvas = document.getElementById("history-canvas");
    if (!canvas) return;
    const ctx = canvas.getContext("2d");

    let historyData = [];
    if (sensorType === "cpu") {
      if (title) title.textContent = "Historique Processeur (CPU)";
      if (sub) sub.textContent = document.getElementById("cpu-name").textContent;
      historyData = this.latestStats.cpu ? this.latestStats.cpu.history : [];
    } else {
      if (title) title.textContent = "Historique Carte Graphique (GPU)";
      if (sub) sub.textContent = document.getElementById("gpu-name").textContent;
      historyData = this.latestStats.gpu_active ? this.latestStats.gpu_active.history : [];
    }

    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = "#0C0F15";
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    ctx.strokeStyle = "rgba(255, 255, 255, 0.08)";
    ctx.lineWidth = 1;
    for (let y = 0; y <= 100; y += 25) {
      const py = canvas.height - (y / 100 * (canvas.height - 20)) - 10;
      ctx.beginPath();
      ctx.moveTo(30, py);
      ctx.lineTo(canvas.width, py);
      ctx.stroke();
      ctx.fillStyle = "#64748B";
      ctx.font = "10px sans-serif";
      ctx.fillText(y + "%", 5, py + 3);
    }

    if (historyData && historyData.length > 1) {
      ctx.strokeStyle = sensorType === "cpu" ? "#00E5FF" : "#FF0080";
      ctx.lineWidth = 2.5;
      ctx.beginPath();
      const stepX = (canvas.width - 40) / (historyData.length - 1);
      historyData.forEach((val, i) => {
        const px = 35 + i * stepX;
        const py = canvas.height - (val / 100 * (canvas.height - 20)) - 10;
        if (i === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
      });
      ctx.stroke();
    }
  }

  hideModal(modalId) {
    const el = document.getElementById(modalId);
    if (el) el.classList.add("hidden");
  }
}

const app = new StreamDeckApp();
window.app = app;
window.addEventListener("DOMContentLoaded", () => app.init());
