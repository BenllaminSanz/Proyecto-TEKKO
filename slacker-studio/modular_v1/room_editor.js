  // ======================== EDITOR DE HABITACIONES ========================
  const roomSelect = document.getElementById("roomSelect");
  const roomInfoBadge = document.getElementById("roomInfoBadge");
  const roomDirtyBadge = document.getElementById("roomDirtyBadge");
  const btnRoomUndo = document.getElementById("btnRoomUndo");
  const btnRoomRedo = document.getElementById("btnRoomRedo");
  const btnRoomReload = document.getElementById("btnRoomReload");
  const btnRoomExportJson = document.getElementById("btnRoomExportJson");
  const btnRoomSave = document.getElementById("btnRoomSave");
  const roomFurnSearch = document.getElementById("roomFurnSearch");
  const roomFurnList = document.getElementById("roomFurnList");
  const roomActorsList = document.getElementById("roomActorsList");
  const roomWallDecosList = document.getElementById("roomWallDecosList");
  const btnRoomAddFurn = document.getElementById("btnRoomAddFurn");
  const btnRoomAddDeco = document.getElementById("btnRoomAddDeco");
  const roomZoomSelect = document.getElementById("roomZoomSelect");
  const roomSnapSelect = document.getElementById("roomSnapSelect");
  const chkRoomGrid = document.getElementById("chkRoomGrid");
  const chkRoomHitbox = document.getElementById("chkRoomHitbox");
  const chkRoomDoors = document.getElementById("chkRoomDoors");
  const chkRoomNpcs = document.getElementById("chkRoomNpcs");
  const btnRoomFlip = document.getElementById("btnRoomFlip");
  const btnRoomDupTop = document.getElementById("btnRoomDupTop");
  const btnRoomDelTop = document.getElementById("btnRoomDelTop");
  const roomCanvas = document.getElementById("roomCanvas");
  const roomCtx = roomCanvas.getContext("2d");
  const roomCursorCoords = document.getElementById("roomCursorCoords");
  const roomInspTitle = document.getElementById("roomInspTitle");
  const rfFootprintBadge = document.getElementById("rfFootprintBadge");
  const roomInspectorEmpty = document.getElementById("roomInspectorEmpty");
  const roomInspectorForm = document.getElementById("roomInspectorForm");
  const roomActorInspectorForm = document.getElementById("roomActorInspectorForm");
  const raOverlapWarn = document.getElementById("raOverlapWarn");
  const raTitle = document.getElementById("raTitle");
  const raSub = document.getElementById("raSub");
  const raRoomWrap = document.getElementById("raRoomWrap");
  const raRoom = document.getElementById("raRoom");
  const raX = document.getElementById("raX");
  const raY = document.getElementById("raY");
  const btnRaYMinus = document.getElementById("btnRaYMinus");
  const btnRaXPlus = document.getElementById("btnRaXPlus");
  const btnRaXMinus = document.getElementById("btnRaXMinus");
  const btnRaYPlus = document.getElementById("btnRaYPlus");
  const raFacingWrap = document.getElementById("raFacingWrap");
  const raFacing = document.getElementById("raFacing");
  const btnRaRotate = document.getElementById("btnRaRotate");
  const rfOverlapWarn = document.getElementById("rfOverlapWarn");
  const rfId = document.getElementById("rfId");
  const rfKind = document.getElementById("rfKind");
  const rfLabel = document.getElementById("rfLabel");
  const rfX = document.getElementById("rfX");
  const rfY = document.getElementById("rfY");
  const btnRfYMinus = document.getElementById("btnRfYMinus");
  const btnRfXPlus = document.getElementById("btnRfXPlus");
  const btnRfXMinus = document.getElementById("btnRfXMinus");
  const btnRfYPlus = document.getElementById("btnRfYPlus");
  const btnRoomFlipBig = document.getElementById("btnRoomFlipBig");
  const rfAction = document.getElementById("rfAction");
  const rfMessage = document.getElementById("rfMessage");
  const btnRoomDupInsp = document.getElementById("btnRoomDupInsp");
  const btnRoomDelInsp = document.getElementById("btnRoomDelInsp");
  const addRoomFurnModal = document.getElementById("addRoomFurnModal");
  const btnCloseAddRoomFurnModal = document.getElementById("btnCloseAddRoomFurnModal");
  const btnCancelAddRoomFurnModal = document.getElementById("btnCancelAddRoomFurnModal");
  const btnSubmitAddRoomFurn = document.getElementById("btnSubmitAddRoomFurn");
  const arfKind = document.getElementById("arfKind");
  const arfLabel = document.getElementById("arfLabel");
  const arfFlipX = document.getElementById("arfFlipX");
  const arfPreviewCanvas = document.getElementById("arfPreviewCanvas");

  let roomsData = null;         // {rooms_cfg, footprints, npc_placements}
  let roomsOrigJson = "";
  let activeRoomId = "bathroom";
  let selectedEntity = null;    // null | {type:"furn", idx} | {type:"npc", key} | {type:"spawn", id}
  let roomBgCache = new Map();  // roomId -> {img, ox, oy, width, height, fallback}
  let roomUndoStack = [];
  let roomRedoStack = [];
  let roomDragging = null;      // {entity, offX, offY, moved, beforeSnap}
  let furnSpriteOffscreen = new Map();
  let charSpriteOffscreen = new Map();

  const ISO_HALF_W = 32;
  const ISO_HALF_H = 16;
  const PLAYER_HALF = 0.24;
  const NPC_HALF = 0.28;
  const FACING_CYCLE = ["SE", "SW", "NW", "NE"];

  function escapeHtml(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function gridToIso(gx, gy, ox, oy) {
    return [ox + (gx - gy) * ISO_HALF_W, oy + (gx + gy) * ISO_HALF_H];
  }
  function isoToGrid(sx, sy, ox, oy) {
    const dx = (sx - ox) / ISO_HALF_W;
    const dy = (sy - oy) / ISO_HALF_H;
    return [(dx + dy) * 0.5, (dy - dx) * 0.5];
  }
  function getActiveRoom() {
    if (!roomsData || !roomsData.rooms_cfg || !roomsData.rooms_cfg.rooms) return null;
    return roomsData.rooms_cfg.rooms[activeRoomId] || null;
  }
  function roomSnapshotStr() {
    if (!roomsData) return "";
    return JSON.stringify({
      rooms_cfg: roomsData.rooms_cfg,
      npc_placements: roomsData.npc_placements || [],
    });
  }
  function restoreRoomSnapshot(snapStr) {
    const parsed = JSON.parse(snapStr);
    roomsData.rooms_cfg = parsed.rooms_cfg;
    roomsData.npc_placements = parsed.npc_placements || [];
  }
  function pushRoomUndo(beforeStr) {
    if (!beforeStr) return;
    roomUndoStack.push(beforeStr);
    if (roomUndoStack.length > 60) roomUndoStack.shift();
    roomRedoStack = [];
    updateRoomDirtyUI();
  }
  function updateRoomDirtyUI() {
    const dirty = Boolean(roomsData && roomSnapshotStr() !== roomsOrigJson);
    roomDirtyBadge.classList.toggle("hidden", !dirty);
    btnRoomUndo.disabled = roomUndoStack.length === 0;
    btnRoomRedo.disabled = roomRedoStack.length === 0;
  }

  // Spawns del jugador en la sala activa (start_pos si es start_room + puertas de otras salas que llegan aqui)
  function getRoomPlayerSpawns(roomId) {
    if (!roomsData || !roomsData.rooms_cfg) return [];
    const cfg = roomsData.rooms_cfg;
    const out = [];
    if (cfg.start_room === roomId && Array.isArray(cfg.start_pos)) {
      out.push({
        id: "__start__",
        label: "Jugador (Inicio del juego)",
        sub: "start_pos",
        get x() { return Number(cfg.start_pos[0]); },
        set x(v) { cfg.start_pos[0] = v; },
        get y() { return Number(cfg.start_pos[1]); },
        set y(v) { cfg.start_pos[1] = v; },
      });
    }
    for (const [srcRid, srcRoom] of Object.entries(cfg.rooms || {})) {
      (srcRoom.doors || []).forEach((door, didx) => {
        if (door.target_room === roomId) {
          out.push({
            id: "door:" + srcRid + ":" + didx,
            label: "Jugador (desde " + (srcRoom.short_name || srcRid) + ")",
            sub: "Entrada por puerta",
            get x() { return Number(door.target_x); },
            set x(v) { door.target_x = v; },
            get y() { return Number(door.target_y); },
            set y(v) { door.target_y = v; },
          });
        }
      });
    }
    return out;
  }

  function getRoomNpcPlacements(roomId) {
    if (!roomsData || !Array.isArray(roomsData.npc_placements)) return [];
    return roomsData.npc_placements.filter((p) => p.room === roomId);
  }

  function getSelectedFurn() {
    const r = getActiveRoom();
    if (!r || !selectedEntity || selectedEntity.type !== "furn") return null;
    if (selectedEntity.idx < 0 || selectedEntity.idx >= (r.furniture || []).length) return null;
    return r.furniture[selectedEntity.idx];
  }
  function getSelectedNpc() {
    if (!roomsData || !selectedEntity || selectedEntity.type !== "npc") return null;
    return (roomsData.npc_placements || []).find((p) => p.key === selectedEntity.key) || null;
  }
  function getSelectedSpawn() {
    if (!selectedEntity || selectedEntity.type !== "spawn") return null;
    return getRoomPlayerSpawns(activeRoomId).find((s) => s.id === selectedEntity.id) || null;
  }

  function getFurnFootprint(furn) {
    const fp = (roomsData && roomsData.footprints && roomsData.footprints[furn.kind]) || [0.75, 0.75];
    return furn.flip_x ? [fp[1], fp[0]] : [fp[0], fp[1]];
  }
  function getFurnAABB(furn) {
    const [fw, fd] = getFurnFootprint(furn);
    const fx = Number(furn.x || 0), fy = Number(furn.y || 0);
    return [fx - fw * 0.5, fy - fd * 0.5, fx + fw * 0.5, fy + fd * 0.5];
  }
  function getActorAABB(x, y, half) {
    return [x - half, y - half, x + half, y + half];
  }
  function aabbOverlap(a, b) {
    return a[0] < b[2] && a[2] > b[0] && a[1] < b[3] && a[3] > b[1];
  }
  function sortIsoDrawables(items) {
    const n = items.length;
    if (n <= 1) return items;
    const adj = Array.from({ length: n }, () => []);
    const indeg = new Array(n).fill(0);
    const eps = 1e-4;
    for (let i = 0; i < n; i++) {
      const [ax0, ay0, ax1, ay1] = items[i].box;
      for (let j = 0; j < n; j++) {
        if (i === j) continue;
        const [bx0, by0, bx1, by1] = items[j].box;
        const aBehind = (ax1 <= bx0 + eps || ay1 <= by0 + eps);
        const bBehind = (bx1 <= ax0 + eps || by1 <= ay0 + eps);
        if (aBehind && !bBehind) { adj[i].push(j); indeg[j]++; }
      }
    }
    const ckey = (idx) => {
      const b = items[idx].box;
      return [(b[0] + b[2]) * 0.5 + (b[1] + b[3]) * 0.5, (b[0] + b[2]) * 0.5];
    };
    const cmp = (a, b) => {
      const ka = ckey(a), kb = ckey(b);
      return ka[0] !== kb[0] ? ka[0] - kb[0] : ka[1] - kb[1];
    };
    const ready = [];
    for (let i = 0; i < n; i++) if (indeg[i] === 0) ready.push(i);
    ready.sort(cmp);
    const order = [];
    while (ready.length) {
      const u = ready.shift();
      order.push(u);
      for (const v of adj[u]) {
        indeg[v]--;
        if (indeg[v] === 0) ready.push(v);
      }
      ready.sort(cmp);
    }
    if (order.length < n) {
      const seen = new Set(order);
      const rest = [];
      for (let i = 0; i < n; i++) if (!seen.has(i)) rest.push(i);
      rest.sort(cmp);
      order.push(...rest);
    }
    return order.map((i) => items[i]);
  }

  // Sprite de mueble desde currFurniture
  function buildFurnCanvas(kind, flipX) {
    const meta = getFurnItem(kind);
    const arr = currFurniture.get(kind);
    if (!meta || !arr) return null;
    const w = Number(meta.w || meta.width || 0), h = Number(meta.h || meta.height || 0);
    if (w <= 0 || h <= 0) return null;
    const c = document.createElement("canvas");
    c.width = w; c.height = h;
    const ctx = c.getContext("2d");
    const img = ctx.createImageData(w, h);
    const d = img.data;
    const ax0 = meta.anchor[0], ay0 = meta.anchor[1];
    if (meta.floor_shadow && meta.floor_shadow.length === 4) {
      const [rx, ry, sdx, sdy] = meta.floor_shadow;
      const sx = flipX ? (w - 1 - (ax0 + sdx)) : (ax0 + sdx);
      const sy = ay0 + sdy;
      ctx.save();
      ctx.fillStyle = "rgba(18, 22, 34, 0.36)";
      ctx.beginPath();
      ctx.ellipse(sx, sy, Math.max(1, rx), Math.max(1, ry), 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }
    for (let y = 0; y < h; y++) {
      for (let x = 0; x < w; x++) {
        const v = arr[y * w + x];
        if (!v) continue;
        const rgb = PAL_RGB[v];
        if (!rgb) continue;
        const tx = flipX ? (w - 1 - x) : x;
        const bi = (y * w + tx) * 4;
        d[bi] = rgb[0]; d[bi + 1] = rgb[1]; d[bi + 2] = rgb[2]; d[bi + 3] = 255;
      }
    }
    const fg = document.createElement("canvas");
    fg.width = w; fg.height = h;
    fg.getContext("2d").putImageData(img, 0, 0);
    ctx.drawImage(fg, 0, 0);
    return { canvas: c, ax: flipX ? (w - 1 - ax0) : ax0, ay: ay0, w, h };
  }

  // Sprite real 40x72 de un personaje (NPC o jugador) desde CATALOG.characters + currModules
  function buildRoomCharCanvas(charId, facing) {
    const ch = (CATALOG.characters || []).find((c) => c.id === charId)
      || (CATALOG.characters || []).find((c) => c.id === "hombre_base");
    if (!ch || !ch.views) return null;
    const f = String(facing || "SE").toUpperCase();
    const viewKey = (f === "NE" || f === "NW") ? "ne_nw" : "se_sw";
    const view = ch.views[viewKey] || ch.views.se_sw;
    if (!view || !view.frames) return null;
    const dirKey = view.frames[f] ? f : view.primary_dir;
    const layers = (view.frames[dirKey] && view.frames[dirKey].f0) || [];
    const c = document.createElement("canvas");
    c.width = 40; c.height = 72;
    const ctx = c.getContext("2d");
    const img = ctx.createImageData(40, 72);
    const data = img.data;
    const applyLut = Boolean(view.has_recolor && view.recolor_luts);
    for (const entry of layers) {
      const rel = entry.module;
      const arr = currModules.get(rel);
      if (!arr) continue;
      const isSh = rel.includes("shadow");
      const dx = entry.dx || 0, dy = entry.dy || 0;
      const flip = Boolean(entry.flip_x);
      const alpha = isSh ? (entry.alpha || 110) : 255;
      const lut = (applyLut && !isSh) ? view.recolor_luts[rel] : null;
      for (let sy = 0; sy < 72; sy++) {
        const ty = sy + dy;
        if (ty < 0 || ty >= 72) continue;
        for (let sx = 0; sx < 40; sx++) {
          const srcX = flip ? (39 - sx) : sx;
          let idx = arr[sy * 40 + srcX];
          if (!idx) continue;
          if (lut && idx < lut.length) idx = lut[idx];
          if (!idx) continue;
          const rgb = PAL_RGB[idx];
          if (!rgb) continue;
          const tx = sx + dx;
          if (tx < 0 || tx >= 40) continue;
          const bi = (ty * 40 + tx) * 4;
          if (alpha >= 255 || data[bi + 3] === 0) {
            data[bi] = rgb[0]; data[bi + 1] = rgb[1]; data[bi + 2] = rgb[2]; data[bi + 3] = alpha;
          } else {
            const a = alpha / 255;
            data[bi] = Math.round(rgb[0] * a + data[bi] * (1 - a));
            data[bi + 1] = Math.round(rgb[1] * a + data[bi + 1] * (1 - a));
            data[bi + 2] = Math.round(rgb[2] * a + data[bi + 2] * (1 - a));
            data[bi + 3] = Math.min(255, data[bi + 3] + alpha);
          }
        }
      }
    }
    ctx.putImageData(img, 0, 0);
    return { canvas: c, ax: 20, ay: 68, w: 40, h: 72 };
  }

  function invalidateRoomSpriteCache() {
    furnSpriteOffscreen.clear();
    charSpriteOffscreen.clear();
  }
  function getFurnSprite(kind, flipX) {
    const key = kind + "|" + (flipX ? "1" : "0");
    if (!furnSpriteOffscreen.has(key)) {
      furnSpriteOffscreen.set(key, buildFurnCanvas(kind, Boolean(flipX)));
    }
    return furnSpriteOffscreen.get(key);
  }
  function getCharSprite(charId, facing) {
    const key = charId + "|" + String(facing || "SE").toUpperCase();
    if (!charSpriteOffscreen.has(key)) {
      charSpriteOffscreen.set(key, buildRoomCharCanvas(charId, facing));
    }
    return charSpriteOffscreen.get(key);
  }

  // Fallback isométrico nativo en JS (funciona 100% incluso offline sin servidor)
  function buildFallbackRoomBg(room) {
    const w = Number(room.width || 6), h = Number(room.height || 6);
    const hasWalls = room.has_walls !== false;
    const WALL_H = 84;
    const SLAB_H = 14;
    const isoW = (w + h) * ISO_HALF_W + 128;
    const isoH = (w + h) * ISO_HALF_H + (hasWalls ? WALL_H : 24) + 160;
    const sw = Math.max(640, isoW);
    const sh = Math.max(480, isoH);
    const ox = Math.floor(sw / 2 + (h - w) * ISO_HALF_W / 2);
    const totalH = (w + h) * ISO_HALF_H + (hasWalls ? WALL_H : 0) + SLAB_H;
    const oy = Math.floor((sh - totalH) / 2 + (hasWalls ? WALL_H : 20) + 14);

    const c = document.createElement("canvas");
    c.width = sw; c.height = sh;
    const ctx = c.getContext("2d");
    const bg = room.bg_color || [24, 30, 44];
    ctx.fillStyle = "rgb(" + bg[0] + "," + bg[1] + "," + bg[2] + ")";
    ctx.fillRect(0, 0, sw, sh);

    const rgbStr = (arr, mul) => {
      const m = mul || 1;
      return "rgb(" + Math.min(255, Math.round(arr[0] * m)) + "," + Math.min(255, Math.round(arr[1] * m)) + "," + Math.min(255, Math.round(arr[2] * m)) + ")";
    };

    // Paredes
    if (hasWalls) {
      const wc = room.wall_color || [220, 212, 194];
      const tc = room.trim_color || [114, 82, 54];
      const pTop = gridToIso(-0.5, -0.5, ox, oy);
      const pEast = gridToIso(w - 0.5, -0.5, ox, oy);
      const pSouthW = gridToIso(-0.5, h - 0.5, ox, oy);
      // Pared Oeste
      ctx.fillStyle = rgbStr(wc, 0.90);
      ctx.beginPath();
      ctx.moveTo(pTop[0], pTop[1]); ctx.lineTo(pSouthW[0], pSouthW[1]);
      ctx.lineTo(pSouthW[0], pSouthW[1] - WALL_H); ctx.lineTo(pTop[0], pTop[1] - WALL_H);
      ctx.closePath(); ctx.fill(); ctx.strokeStyle = "#10121c"; ctx.stroke();
      // Pared Norte
      ctx.fillStyle = rgbStr(wc, 1.0);
      ctx.beginPath();
      ctx.moveTo(pTop[0], pTop[1]); ctx.lineTo(pEast[0], pEast[1]);
      ctx.lineTo(pEast[0], pEast[1] - WALL_H); ctx.lineTo(pTop[0], pTop[1] - WALL_H);
      ctx.closePath(); ctx.fill(); ctx.strokeStyle = "#10121c"; ctx.stroke();
      // Zócalo
      ctx.strokeStyle = rgbStr(tc, 1.0); ctx.lineWidth = 4;
      ctx.beginPath(); ctx.moveTo(pSouthW[0], pSouthW[1] - 3); ctx.lineTo(pTop[0], pTop[1] - 3); ctx.lineTo(pEast[0], pEast[1] - 3); ctx.stroke();
      ctx.lineWidth = 1;
    }

    // Pisos
    const fa = room.floor_color_a || [196, 158, 110];
    const fb = room.floor_color_b || [182, 144, 98];
    const pathSet = new Set((room.path_tiles || []).map((t) => t[0] + "," + t[1]));
    for (let gy = 0; gy < h; gy++) {
      for (let gx = 0; gx < w; gx++) {
        const isPath = pathSet.has(gx + "," + gy);
        const col = isPath ? [188, 178, 156] : (((gx + gy) % 2 === 0) ? fa : fb);
        drawIsoQuad(ctx, gx - 0.5, gy - 0.5, gx + 0.5, gy + 0.5, ox, oy, "rgba(16,18,28,0.22)", rgbStr(col, 1));
      }
    }

    // Losa inferior
    const pSW = gridToIso(-0.5, h - 0.5, ox, oy);
    const pSE = gridToIso(w - 0.5, h - 0.5, ox, oy);
    const pNE = gridToIso(w - 0.5, -0.5, ox, oy);
    ctx.fillStyle = "rgba(44, 52, 68, 0.95)";
    ctx.beginPath();
    ctx.moveTo(pSW[0], pSW[1]); ctx.lineTo(pSE[0], pSE[1]);
    ctx.lineTo(pSE[0], pSE[1] + SLAB_H); ctx.lineTo(pSW[0], pSW[1] + SLAB_H);
    ctx.closePath(); ctx.fill();
    ctx.fillStyle = "rgba(30, 36, 50, 0.95)";
    ctx.beginPath();
    ctx.moveTo(pSE[0], pSE[1]); ctx.lineTo(pNE[0], pNE[1]);
    ctx.lineTo(pNE[0], pNE[1] + SLAB_H); ctx.lineTo(pSE[0], pSE[1] + SLAB_H);
    ctx.closePath(); ctx.fill();

    // Tapetes de puertas
    for (const door of (room.doors || [])) {
      const dx = Number(door.x), dy = Number(door.y);
      drawIsoQuad(ctx, dx - 0.35, dy - 0.35, dx + 0.35, dy + 0.35, ox, oy, "#945a28", "#e8b84b");
    }

    return { img: c, ox, oy, width: sw, height: sh, fallback: true };
  }

  async function fetchRoomBg(roomId, overrideRoom) {
    const room = overrideRoom || getActiveRoom();
    if (serverOnline) {
      try {
        let res;
        if (overrideRoom) {
          res = await fetch("/api/rooms/bg", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ room_id: roomId, room: overrideRoom }),
          });
        } else {
          res = await fetch("/api/rooms/bg?room=" + encodeURIComponent(roomId), { cache: "no-store" });
        }
        if (res.ok) {
          const data = await res.json();
          if (data.ok && data.png_b64) {
            const img = await new Promise((resolve, reject) => {
              const im = new Image();
              im.onload = () => resolve(im);
              im.onerror = reject;
              im.src = data.png_b64;
            });
            const entry = { img, ox: data.ox, oy: data.oy, width: data.width, height: data.height, fallback: false };
            roomBgCache.set(roomId, entry);
            return entry;
          }
        }
      } catch (_e) {
        // fallback debajo
      }
    }
    if (room) {
      const fb = buildFallbackRoomBg(room);
      roomBgCache.set(roomId, fb);
      return fb;
    }
    return null;
  }

  function initRoomsFromEmbedded() {
    if (!CATALOG || !CATALOG.rooms_studio || !CATALOG.rooms_studio.rooms_cfg) return false;
    roomsData = JSON.parse(JSON.stringify(CATALOG.rooms_studio));
    roomsOrigJson = roomSnapshotStr();
    roomUndoStack = [];
    roomRedoStack = [];
    roomBgCache.clear();
    populateRoomSelect();
    populateKindSelects();
    if (!roomsData.rooms_cfg.rooms[activeRoomId]) {
      activeRoomId = Object.keys(roomsData.rooms_cfg.rooms)[0] || "dorm";
    }
    roomSelect.value = activeRoomId;
    selectedEntity = null;
    updateRoomDirtyUI();
    return true;
  }

  async function loadRoomsFromServer(forceReload) {
    if (!roomsData && !forceReload) {
      initRoomsFromEmbedded();
    }
    if (serverOnline && (forceReload || !roomsData)) {
      try {
        const res = await fetch("/api/rooms", { cache: "no-store" });
        if (res.ok) {
          const data = await res.json();
          if (data && data.ok && data.rooms_cfg) {
            roomsData = data;
            roomsOrigJson = roomSnapshotStr();
            roomUndoStack = [];
            roomRedoStack = [];
            roomBgCache.clear();
            populateRoomSelect();
            populateKindSelects();
            if (!roomsData.rooms_cfg.rooms[activeRoomId]) {
              activeRoomId = Object.keys(roomsData.rooms_cfg.rooms)[0] || "dorm";
            }
            roomSelect.value = activeRoomId;
            selectedEntity = null;
          }
        }
      } catch (_err) {
        // mantiene datos embebidos
      }
    }
    if (!roomsData) {
      toast("No se encontraron datos de habitaciones.");
      return;
    }
    if (!roomBgCache.has(activeRoomId) || forceReload) {
      await fetchRoomBg(activeRoomId, getActiveRoom());
    }
    updateRoomDirtyUI();
    renderRoomView();
  }

  async function enterRoomsSection() {
    invalidateRoomSpriteCache();
    await loadRoomsFromServer(false);
  }

  function populateRoomSelect() {
    if (!roomsData) return;
    for (const sel of [roomSelect, raRoom]) {
      sel.innerHTML = "";
      for (const [rid, r] of Object.entries(roomsData.rooms_cfg.rooms)) {
        const opt = document.createElement("option");
        opt.value = rid;
        opt.textContent = (r.short_name || r.name || rid) + " (" + r.width + "x" + r.height + ")";
        sel.appendChild(opt);
      }
    }
  }

  function populateKindSelects() {
    const items = (CATALOG.furniture_items || []).slice().sort((a, b) => a.id.localeCompare(b.id));
    for (const sel of [rfKind, arfKind]) {
      sel.innerHTML = "";
      for (const it of items) {
        if (String(it.id).startsWith("poster_")) continue;
        const opt = document.createElement("option");
        opt.value = it.id;
        opt.textContent = it.name + " (" + it.id + ")";
        sel.appendChild(opt);
      }
    }
  }

  function checkFurnWarnings(room, idx) {
    const f = (room.furniture || [])[idx];
    if (!f) return "";
    const box = getFurnAABB(f);
    const warns = [];
    (room.furniture || []).forEach((other, j) => {
      if (j === idx) return;
      if (aabbOverlap(box, getFurnAABB(other))) warns.push("Choca con " + (other.label || other.id));
    });
    for (const npc of getRoomNpcPlacements(activeRoomId)) {
      if (aabbOverlap(box, getActorAABB(npc.x, npc.y, NPC_HALF))) warns.push("Choca con NPC " + npc.name);
    }
    for (const sp of getRoomPlayerSpawns(activeRoomId)) {
      if (aabbOverlap(box, getActorAABB(sp.x, sp.y, PLAYER_HALF))) warns.push("Bloquea " + sp.label);
    }
    for (const door of (room.doors || [])) {
      const dx = Number(door.x), dy = Number(door.y);
      const cx = Math.max(box[0], Math.min(dx, box[2]));
      const cy = Math.max(box[1], Math.min(dy, box[3]));
      if (Math.hypot(dx - cx, dy - cy) < 0.35) warns.push("Cerca de puerta: " + (door.label || "Salida"));
    }
    return warns.join(" · ");
  }

  function checkActorWarnings(room, x, y, half, selfKey) {
    const box = getActorAABB(x, y, half);
    const warns = [];
    if (x - half < -0.45 || y - half < -0.45 || x + half > room.width - 0.55 || y + half > room.height - 0.55) {
      warns.push("Fuera del borde caminable de la sala");
    }
    for (const f of (room.furniture || [])) {
      if (aabbOverlap(box, getFurnAABB(f))) warns.push("Choca con " + (f.label || f.id));
    }
    for (const npc of getRoomNpcPlacements(activeRoomId)) {
      if ("npc:" + npc.key === selfKey) continue;
      if (aabbOverlap(box, getActorAABB(npc.x, npc.y, NPC_HALF))) warns.push("Choca con " + npc.name);
    }
    return warns.join(" · ");
  }

  function renderRoomFurnList() {
    const room = getActiveRoom();
    roomFurnList.innerHTML = "";
    if (!room) return;
    const q = (roomFurnSearch.value || "").trim().toLowerCase();
    const list = room.furniture || [];
    const npcs = getRoomNpcPlacements(activeRoomId);
    const spawns = getRoomPlayerSpawns(activeRoomId);
    roomInfoBadge.textContent = room.width + "x" + room.height + " · " + list.length + " muebles · " + npcs.length + " NPCs";
    list.forEach((f, idx) => {
      const hay = (String(f.label || "") + " " + String(f.id || "") + " " + String(f.kind || "")).toLowerCase();
      if (q && !hay.includes(q)) return;
      const isActive = Boolean(selectedEntity && selectedEntity.type === "furn" && selectedEntity.idx === idx);
      const hasWarn = Boolean(checkFurnWarnings(room, idx));
      const div = document.createElement("div");
      div.className = "room-furn-item" + (isActive ? " active" : "");
      if (hasWarn) div.style.borderColor = "#a83a4c";
      div.innerHTML =
        '<div class="rfi-main">' +
          '<div class="rfi-title">' + (hasWarn ? '⚠ ' : '') + escapeHtml(f.label || f.id) + '</div>' +
          '<div class="rfi-sub">' + escapeHtml(f.kind) + ' · (' + Number(f.x).toFixed(2) + ', ' + Number(f.y).toFixed(2) + ')</div>' +
        '</div>' +
        (f.flip_x ? '<span class="rfi-flip" title="Girado / volteado">⇄</span>' : '');
      div.addEventListener("click", () => {
        selectedEntity = { type: "furn", idx };
        renderRoomView();
      });
      roomFurnList.appendChild(div);
    });

    // Lista de Personajes y Spawns
    roomActorsList.innerHTML = "";
    for (const sp of spawns) {
      const isAct = Boolean(selectedEntity && selectedEntity.type === "spawn" && selectedEntity.id === sp.id);
      const hasW = Boolean(checkActorWarnings(room, sp.x, sp.y, PLAYER_HALF, "spawn:" + sp.id));
      const div = document.createElement("div");
      div.className = "room-furn-item" + (isAct ? " active" : "");
      if (hasW) div.style.borderColor = "#a83a4c";
      div.innerHTML =
        '<div class="rfi-main">' +
          '<div class="rfi-title">' + (hasW ? '⚠ ' : '🚪 ') + escapeHtml(sp.label) + '</div>' +
          '<div class="rfi-sub">(' + sp.x.toFixed(2) + ', ' + sp.y.toFixed(2) + ')</div>' +
        '</div>';
      div.addEventListener("click", () => {
        selectedEntity = { type: "spawn", id: sp.id };
        renderRoomView();
      });
      roomActorsList.appendChild(div);
    }
    for (const npc of npcs) {
      const isAct = Boolean(selectedEntity && selectedEntity.type === "npc" && selectedEntity.key === npc.key);
      const hasW = Boolean(checkActorWarnings(room, npc.x, npc.y, NPC_HALF, "npc:" + npc.key));
      const div = document.createElement("div");
      div.className = "room-furn-item" + (isAct ? " active" : "");
      if (hasW) div.style.borderColor = "#a83a4c";
      div.innerHTML =
        '<div class="rfi-main">' +
          '<div class="rfi-title">' + (hasW ? '⚠ ' : '👤 ') + escapeHtml(npc.name) + '</div>' +
          '<div class="rfi-sub">' + escapeHtml(npc.time_label) + ' · (' + Number(npc.x).toFixed(2) + ', ' + Number(npc.y).toFixed(2) + ')</div>' +
        '</div>' +
        '<span class="rfi-flip">' + escapeHtml(npc.facing) + '</span>';
      div.addEventListener("click", () => {
        selectedEntity = { type: "npc", key: npc.key };
        renderRoomView();
      });
      roomActorsList.appendChild(div);
    }
    if (!spawns.length && !npcs.length) {
      roomActorsList.innerHTML = '<span class="hint">No hay NPCs ni spawns en esta sala.</span>';
    }
  }

  function renderRoomWallDecos() {
    const room = getActiveRoom();
    roomWallDecosList.innerHTML = "";
    if (!room) return;
    const decos = room.wall_decos || [];
    if (!room.has_walls) {
      roomWallDecosList.innerHTML = '<span class="hint">Sala exterior (sin paredes).</span>';
      btnRoomAddDeco.disabled = true;
      return;
    }
    btnRoomAddDeco.disabled = false;
    decos.forEach((d, idx) => {
      const row = document.createElement("div");
      row.className = "room-deco-row";
      const sideSel = document.createElement("select");
      sideSel.innerHTML = '<option value="north">Norte</option><option value="west">Oeste</option>';
      sideSel.value = d.side || "north";
      const kindSel = document.createElement("select");
      kindSel.innerHTML = '<option value="window">Ventana</option><option value="poster">Poster</option><option value="poster_gender">Poster gen.</option><option value="poster_retro">Poster retro</option>';
      kindSel.value = d.kind || "poster";
      const posInp = document.createElement("input");
      posInp.type = "number"; posInp.step = "0.1"; posInp.style.width = "52px";
      posInp.value = Number(d.pos || 1).toFixed(1);
      const delBtn = document.createElement("button");
      delBtn.className = "mini-btn danger-btn"; delBtn.textContent = "✕"; delBtn.title = "Quitar decoración";
      const onChange = async () => {
        pushRoomUndo(roomSnapshotStr());
        d.side = sideSel.value;
        d.kind = kindSel.value;
        d.pos = Math.max(0.3, Math.round(Number(posInp.value || 1) * 10) / 10);
        await fetchRoomBg(activeRoomId, room);
        updateRoomDirtyUI();
        renderRoomCanvas();
      };
      sideSel.addEventListener("change", onChange);
      kindSel.addEventListener("change", onChange);
      posInp.addEventListener("change", onChange);
      delBtn.addEventListener("click", async () => {
        pushRoomUndo(roomSnapshotStr());
        decos.splice(idx, 1);
        await fetchRoomBg(activeRoomId, room);
        updateRoomDirtyUI();
        renderRoomView();
      });
      row.append(sideSel, kindSel, posInp, delBtn);
      roomWallDecosList.appendChild(row);
    });
  }

  function renderRoomInspector() {
    const room = getActiveRoom();
    const f = getSelectedFurn();
    const npc = getSelectedNpc();
    const sp = getSelectedSpawn();
    const isFurn = Boolean(room && f);
    const isNpc = Boolean(room && npc);
    const isSpawn = Boolean(room && sp);

    roomInspectorEmpty.classList.toggle("hidden", isFurn || isNpc || isSpawn);
    roomInspectorForm.classList.toggle("hidden", !isFurn);
    roomActorInspectorForm.classList.toggle("hidden", !(isNpc || isSpawn));

    btnRoomFlip.disabled = !(isFurn || isNpc);
    btnRoomDupTop.disabled = !isFurn;
    btnRoomDelTop.disabled = !isFurn;

    if (isFurn) {
      roomInspTitle.textContent = "Inspector de mueble";
      const [fw, fd] = getFurnFootprint(f);
      rfFootprintBadge.textContent = fw.toFixed(2) + " × " + fd.toFixed(2);
      rfId.value = f.id || "";
      if (![...rfKind.options].some((o) => o.value === f.kind)) {
        const opt = document.createElement("option");
        opt.value = f.kind; opt.textContent = f.kind;
        rfKind.appendChild(opt);
      }
      rfKind.value = f.kind;
      rfLabel.value = f.label || "";
      rfX.value = Number(f.x).toFixed(2);
      rfY.value = Number(f.y).toFixed(2);
      rfAction.value = f.action || "";
      rfMessage.value = f.message || "";
      btnRoomFlipBig.textContent = f.flip_x ? "⇄ Girar / Voltear (Volteado ⇄)" : "⇄ Girar / Voltear (Normal)";
      const warn = checkFurnWarnings(room, selectedEntity.idx);
      rfOverlapWarn.textContent = warn ? "⚠ " + warn : "";
      rfOverlapWarn.classList.toggle("hidden", !warn);
      return;
    }

    if (isNpc) {
      roomInspTitle.textContent = "Inspector de NPC";
      rfFootprintBadge.textContent = "0.56 × 0.56";
      raTitle.textContent = "👤 " + npc.name;
      raSub.textContent = "ID: " + npc.npc_id + " · Horario: " + npc.time_label;
      raRoomWrap.classList.remove("hidden");
      raFacingWrap.classList.remove("hidden");
      raRoom.value = npc.room;
      raX.value = Number(npc.x).toFixed(2);
      raY.value = Number(npc.y).toFixed(2);
      raFacing.value = npc.facing || "SE";
      const warn = checkActorWarnings(room, npc.x, npc.y, NPC_HALF, "npc:" + npc.key);
      raOverlapWarn.textContent = warn ? "⚠ " + warn : "";
      raOverlapWarn.classList.toggle("hidden", !warn);
      return;
    }

    if (isSpawn) {
      roomInspTitle.textContent = "Spawn del Jugador";
      rfFootprintBadge.textContent = "0.48 × 0.48";
      raTitle.textContent = "🚪 " + sp.label;
      raSub.textContent = sp.sub + " (donde aparece el jugador)";
      raRoomWrap.classList.add("hidden");
      raFacingWrap.classList.add("hidden");
      raX.value = sp.x.toFixed(2);
      raY.value = sp.y.toFixed(2);
      const warn = checkActorWarnings(room, sp.x, sp.y, PLAYER_HALF, "spawn:" + sp.id);
      raOverlapWarn.textContent = warn ? "⚠ " + warn : "";
      raOverlapWarn.classList.toggle("hidden", !warn);
      return;
    }

    roomInspTitle.textContent = "Inspector";
    rfFootprintBadge.textContent = "-";
  }

  function drawIsoQuad(ctx, x0, y0, x1, y1, ox, oy, stroke, fill) {
    const p1 = gridToIso(x0, y0, ox, oy);
    const p2 = gridToIso(x1, y0, ox, oy);
    const p3 = gridToIso(x1, y1, ox, oy);
    const p4 = gridToIso(x0, y1, ox, oy);
    ctx.beginPath();
    ctx.moveTo(p1[0], p1[1]); ctx.lineTo(p2[0], p2[1]);
    ctx.lineTo(p3[0], p3[1]); ctx.lineTo(p4[0], p4[1]);
    ctx.closePath();
    if (fill) { ctx.fillStyle = fill; ctx.fill(); }
    if (stroke) { ctx.strokeStyle = stroke; ctx.stroke(); }
  }

  function buildRoomDrawables(room) {
    const items = [];
    (room.furniture || []).forEach((f, idx) => {
      items.push({
        type: "furn",
        idx,
        furn: f,
        box: getFurnAABB(f),
      });
    });
    if (chkRoomNpcs.checked) {
      for (const npc of getRoomNpcPlacements(activeRoomId)) {
        items.push({
          type: "npc",
          key: npc.key,
          npc,
          box: getActorAABB(npc.x, npc.y, NPC_HALF),
        });
      }
      for (const sp of getRoomPlayerSpawns(activeRoomId)) {
        items.push({
          type: "spawn",
          id: sp.id,
          spawn: sp,
          box: getActorAABB(sp.x, sp.y, PLAYER_HALF),
        });
      }
    }
    return sortIsoDrawables(items);
  }

  function renderRoomCanvas() {
    const room = getActiveRoom();
    let bg = roomBgCache.get(activeRoomId);
    if (!room) return;
    if (!bg) {
      bg = buildFallbackRoomBg(room);
      roomBgCache.set(activeRoomId, bg);
    }
    const zoom = Number(roomZoomSelect.value || 1.5);
    const Wc = bg.width, Hc = bg.height;
    roomCanvas.width = Wc;
    roomCanvas.height = Hc;
    roomCanvas.style.width = Math.round(Wc * zoom) + "px";
    roomCanvas.style.height = Math.round(Hc * zoom) + "px";
    roomCtx.imageSmoothingEnabled = false;
    roomCtx.clearRect(0, 0, Wc, Hc);
    roomCtx.drawImage(bg.img, 0, 0);

    const ox = bg.ox, oy = bg.oy;

    if (chkRoomGrid.checked) {
      roomCtx.save();
      roomCtx.lineWidth = 1;
      roomCtx.strokeStyle = "rgba(255, 255, 255, 0.14)";
      for (let gx = 0; gx <= room.width; gx++) {
        const a = gridToIso(gx - 0.5, -0.5, ox, oy);
        const b = gridToIso(gx - 0.5, room.height - 0.5, ox, oy);
        roomCtx.beginPath(); roomCtx.moveTo(a[0], a[1]); roomCtx.lineTo(b[0], b[1]); roomCtx.stroke();
      }
      for (let gy = 0; gy <= room.height; gy++) {
        const a = gridToIso(-0.5, gy - 0.5, ox, oy);
        const b = gridToIso(room.width - 0.5, gy - 0.5, ox, oy);
        roomCtx.beginPath(); roomCtx.moveTo(a[0], a[1]); roomCtx.lineTo(b[0], b[1]); roomCtx.stroke();
      }
      roomCtx.restore();
    }

    if (chkRoomDoors.checked) {
      roomCtx.save();
      roomCtx.lineWidth = 1.5;
      for (const door of (room.doors || [])) {
        const dx = Number(door.x), dy = Number(door.y);
        drawIsoQuad(roomCtx, dx - 0.42, dy - 0.42, dx + 0.42, dy + 0.42, ox, oy, "#59e0ff", "rgba(89, 224, 255, 0.18)");
        const [sx, sy] = gridToIso(dx, dy, ox, oy);
        roomCtx.font = "bold 10px monospace";
        roomCtx.fillStyle = "#d9f7ff";
        roomCtx.textAlign = "center";
        roomCtx.fillText("PUERTA", sx, sy + 3);
      }
      roomCtx.restore();
    }

    const sorted = buildRoomDrawables(room);

    // Hitboxes AABB en el piso
    if (chkRoomHitbox.checked) {
      roomCtx.save();
      roomCtx.lineWidth = 1;
      for (const item of sorted) {
        const b = item.box;
        let isSel = false, hasWarn = false, baseStroke = "rgba(110, 220, 170, 0.55)", baseFill = "rgba(110, 220, 170, 0.10)";
        if (item.type === "furn") {
          isSel = Boolean(selectedEntity && selectedEntity.type === "furn" && selectedEntity.idx === item.idx);
          hasWarn = Boolean(checkFurnWarnings(room, item.idx));
        } else if (item.type === "npc") {
          isSel = Boolean(selectedEntity && selectedEntity.type === "npc" && selectedEntity.key === item.key);
          hasWarn = Boolean(checkActorWarnings(room, item.npc.x, item.npc.y, NPC_HALF, "npc:" + item.key));
          baseStroke = "#ff8fe6"; baseFill = "rgba(255, 143, 230, 0.22)";
        } else if (item.type === "spawn") {
          isSel = Boolean(selectedEntity && selectedEntity.type === "spawn" && selectedEntity.id === item.id);
          hasWarn = Boolean(checkActorWarnings(room, item.spawn.x, item.spawn.y, PLAYER_HALF, "spawn:" + item.id));
          baseStroke = "#6cf0a0"; baseFill = "rgba(108, 240, 160, 0.24)";
        }
        const stroke = hasWarn ? "#ff5268" : (isSel ? "#ffd859" : baseStroke);
        const fill = hasWarn ? "rgba(255, 65, 92, 0.30)" : (isSel ? "rgba(255, 216, 89, 0.28)" : baseFill);
        drawIsoQuad(roomCtx, b[0], b[1], b[2], b[3], ox, oy, stroke, fill);
      }
      roomCtx.restore();
    }

    // Dibujar sprites en orden topológico isométrico exacto
    for (const item of sorted) {
      if (item.type === "furn") {
        const f = item.furn;
        const sp = getFurnSprite(f.kind, Boolean(f.flip_x));
        const [sx, sy] = gridToIso(Number(f.x), Number(f.y), ox, oy);
        if (sp) {
          roomCtx.drawImage(sp.canvas, Math.round(sx - sp.ax), Math.round(sy - sp.ay));
        } else {
          roomCtx.fillStyle = "#e066ff";
          roomCtx.fillRect(Math.round(sx - 10), Math.round(sy - 18), 20, 20);
        }
      } else if (item.type === "npc") {
        const n = item.npc;
        const sp = getCharSprite(n.npc_id, n.facing);
        const [sx, sy] = gridToIso(Number(n.x), Number(n.y), ox, oy);
        if (sp) roomCtx.drawImage(sp.canvas, Math.round(sx - sp.ax), Math.round(sy - sp.ay));
        roomCtx.save();
        const tag = n.name + " (" + n.facing + ")";
        roomCtx.font = "bold 10px sans-serif";
        const tw = roomCtx.measureText(tag).width + 8;
        roomCtx.fillStyle = "rgba(20, 26, 38, 0.85)";
        roomCtx.fillRect(Math.round(sx - tw / 2), Math.round(sy - 76), Math.round(tw), 14);
        roomCtx.strokeStyle = "#ff8fe6";
        roomCtx.strokeRect(Math.round(sx - tw / 2), Math.round(sy - 76), Math.round(tw), 14);
        roomCtx.fillStyle = "#fff";
        roomCtx.textAlign = "center";
        roomCtx.fillText(tag, sx, sy - 66);
        roomCtx.restore();
      } else if (item.type === "spawn") {
        const s = item.spawn;
        const sp = getCharSprite("hombre_base", "SE");
        const [sx, sy] = gridToIso(s.x, s.y, ox, oy);
        roomCtx.save();
        roomCtx.globalAlpha = 0.72;
        if (sp) roomCtx.drawImage(sp.canvas, Math.round(sx - sp.ax), Math.round(sy - sp.ay));
        roomCtx.globalAlpha = 1;
        const tag = s.id === "__start__" ? "INICIO" : "SPAWN";
        roomCtx.font = "bold 9px monospace";
        const tw = roomCtx.measureText(tag).width + 8;
        roomCtx.fillStyle = "rgba(18, 42, 32, 0.9)";
        roomCtx.fillRect(Math.round(sx - tw / 2), Math.round(sy - 74), Math.round(tw), 13);
        roomCtx.strokeStyle = "#6cf0a0";
        roomCtx.strokeRect(Math.round(sx - tw / 2), Math.round(sy - 74), Math.round(tw), 13);
        roomCtx.fillStyle = "#d8ffe8";
        roomCtx.textAlign = "center";
        roomCtx.fillText(tag, sx, sy - 64);
        roomCtx.restore();
      }
    }

    // Overlay explícito de colisiones AABB ENCIMA de los sprites (para ver límites aunque el mueble sea alto)
    if (chkRoomHitbox.checked) {
      roomCtx.save();
      for (const item of sorted) {
        const b = item.box;
        let isSel = false, hasWarn = false, cx = 0, cy = 0;
        let stroke = "rgba(88, 240, 172, 0.85)";
        if (item.type === "furn") {
          isSel = Boolean(selectedEntity && selectedEntity.type === "furn" && selectedEntity.idx === item.idx);
          hasWarn = Boolean(checkFurnWarnings(room, item.idx));
          cx = Number(item.furn.x); cy = Number(item.furn.y);
        } else if (item.type === "npc") {
          isSel = Boolean(selectedEntity && selectedEntity.type === "npc" && selectedEntity.key === item.key);
          hasWarn = Boolean(checkActorWarnings(room, item.npc.x, item.npc.y, NPC_HALF, "npc:" + item.key));
          cx = Number(item.npc.x); cy = Number(item.npc.y);
          stroke = "rgba(255, 143, 230, 0.92)";
        } else if (item.type === "spawn") {
          isSel = Boolean(selectedEntity && selectedEntity.type === "spawn" && selectedEntity.id === item.id);
          hasWarn = Boolean(checkActorWarnings(room, item.spawn.x, item.spawn.y, PLAYER_HALF, "spawn:" + item.id));
          cx = item.spawn.x; cy = item.spawn.y;
          stroke = "rgba(108, 240, 160, 0.92)";
        }
        if (hasWarn) {
          roomCtx.setLineDash([]);
          roomCtx.lineWidth = 2;
          drawIsoQuad(roomCtx, b[0], b[1], b[2], b[3], ox, oy, "#ff425c", "rgba(255, 48, 76, 0.22)");
          const [sx, sy] = gridToIso(cx, cy, ox, oy);
          roomCtx.font = "bold 9px monospace";
          const txt = "CHOQUE";
          const tw = roomCtx.measureText(txt).width + 6;
          roomCtx.fillStyle = "rgba(180, 22, 46, 0.92)";
          roomCtx.fillRect(Math.round(sx - tw / 2), Math.round(sy - 8), Math.round(tw), 12);
          roomCtx.fillStyle = "#fff";
          roomCtx.textAlign = "center";
          roomCtx.fillText(txt, sx, sy + 1);
        } else if (!isSel) {
          roomCtx.setLineDash([4, 3]);
          roomCtx.lineWidth = 1.25;
          drawIsoQuad(roomCtx, b[0], b[1], b[2], b[3], ox, oy, stroke, null);
          const [sx, sy] = gridToIso(cx, cy, ox, oy);
          roomCtx.setLineDash([]);
          roomCtx.fillStyle = stroke;
          roomCtx.beginPath(); roomCtx.arc(sx, sy, 2, 0, Math.PI * 2); roomCtx.fill();
        }
      }
      roomCtx.setLineDash([]);
      roomCtx.restore();
    }

    // Resaltado del elemento seleccionado
    let selBox = null, selX = 0, selY = 0;
    const f = getSelectedFurn();
    const npc = getSelectedNpc();
    const sp = getSelectedSpawn();
    if (f) { selBox = getFurnAABB(f); selX = Number(f.x); selY = Number(f.y); }
    else if (npc) { selBox = getActorAABB(npc.x, npc.y, NPC_HALF); selX = npc.x; selY = npc.y; }
    else if (sp) { selBox = getActorAABB(sp.x, sp.y, PLAYER_HALF); selX = sp.x; selY = sp.y; }

    if (selBox) {
      const [sx, sy] = gridToIso(selX, selY, ox, oy);
      roomCtx.save();
      roomCtx.lineWidth = 2;
      drawIsoQuad(roomCtx, selBox[0], selBox[1], selBox[2], selBox[3], ox, oy, "#ffd859", "rgba(255, 216, 89, 0.14)");
      roomCtx.fillStyle = "#ffd859";
      roomCtx.beginPath(); roomCtx.arc(sx, sy, 3.5, 0, Math.PI * 2); roomCtx.fill();
      roomCtx.strokeStyle = "#10121c"; roomCtx.lineWidth = 1; roomCtx.stroke();
      roomCtx.restore();
    }
  }

  function renderRoomView() {
    renderRoomFurnList();
    renderRoomWallDecos();
    renderRoomInspector();
    renderRoomCanvas();
  }

  function getRoomCanvasPoint(evt) {
    const rect = roomCanvas.getBoundingClientRect();
    const scaleX = roomCanvas.width / Math.max(1, rect.width);
    const scaleY = roomCanvas.height / Math.max(1, rect.height);
    return [(evt.clientX - rect.left) * scaleX, (evt.clientY - rect.top) * scaleY];
  }

  function hitTestRoomEntity(mx, my) {
    const room = getActiveRoom();
    const bg = roomBgCache.get(activeRoomId);
    if (!room || !bg) return null;
    const sorted = buildRoomDrawables(room);
    for (let i = sorted.length - 1; i >= 0; i--) {
      const item = sorted[i];
      let sp = null, gx = 0, gy = 0;
      if (item.type === "furn") {
        sp = getFurnSprite(item.furn.kind, Boolean(item.furn.flip_x));
        gx = Number(item.furn.x); gy = Number(item.furn.y);
      } else if (item.type === "npc") {
        sp = getCharSprite(item.npc.npc_id, item.npc.facing);
        gx = Number(item.npc.x); gy = Number(item.npc.y);
      } else if (item.type === "spawn") {
        sp = getCharSprite("hombre_base", "SE");
        gx = item.spawn.x; gy = item.spawn.y;
      }
      if (sp) {
        const [sx, sy] = gridToIso(gx, gy, bg.ox, bg.oy);
        const lx = Math.floor(mx - (sx - sp.ax));
        const ly = Math.floor(my - (sy - sp.ay));
        if (lx >= 0 && lx < sp.w && ly >= 0 && ly < sp.h) {
          const px = sp.canvas.getContext("2d").getImageData(lx, ly, 1, 1).data;
          if (px[3] > 20) {
            if (item.type === "furn") return { type: "furn", idx: item.idx };
            if (item.type === "npc") return { type: "npc", key: item.key };
            return { type: "spawn", id: item.id };
          }
        }
      }
    }
    const [gx, gy] = isoToGrid(mx, my, bg.ox, bg.oy);
    for (let i = sorted.length - 1; i >= 0; i--) {
      const b = sorted[i].box;
      if (gx >= b[0] && gx <= b[2] && gy >= b[1] && gy <= b[3]) {
        const item = sorted[i];
        if (item.type === "furn") return { type: "furn", idx: item.idx };
        if (item.type === "npc") return { type: "npc", key: item.key };
        return { type: "spawn", id: item.id };
      }
    }
    return null;
  }

  function snapCoord(v, step) { return Math.round(v / step) * step; }
  function clampRoomCoord(val, limit) { return Math.max(-0.2, Math.min(limit - 0.2, val)); }

  function flipOrRotateSelected() {
    const f = getSelectedFurn();
    if (f) {
      pushRoomUndo(roomSnapshotStr());
      if (f.flip_x) delete f.flip_x; else f.flip_x = true;
      updateRoomDirtyUI();
      renderRoomView();
      return;
    }
    const npc = getSelectedNpc();
    if (npc) {
      pushRoomUndo(roomSnapshotStr());
      const curIdx = FACING_CYCLE.indexOf(String(npc.facing || "SE").toUpperCase());
      npc.facing = FACING_CYCLE[(curIdx + 1) % FACING_CYCLE.length];
      updateRoomDirtyUI();
      renderRoomView();
    }
  }

  function nudgeSelectedEntity(dx, dy) {
    const room = getActiveRoom();
    if (!room) return;
    const f = getSelectedFurn();
    const npc = getSelectedNpc();
    const sp = getSelectedSpawn();
    if (!f && !npc && !sp) return;
    pushRoomUndo(roomSnapshotStr());
    if (f) {
      f.x = Math.round(clampRoomCoord(Number(f.x) + dx, room.width) * 100) / 100;
      f.y = Math.round(clampRoomCoord(Number(f.y) + dy, room.height) * 100) / 100;
    } else if (npc) {
      npc.x = Math.round(clampRoomCoord(Number(npc.x) + dx, room.width) * 100) / 100;
      npc.y = Math.round(clampRoomCoord(Number(npc.y) + dy, room.height) * 100) / 100;
    } else if (sp) {
      sp.x = Math.round(clampRoomCoord(sp.x + dx, room.width) * 100) / 100;
      sp.y = Math.round(clampRoomCoord(sp.y + dy, room.height) * 100) / 100;
    }
    updateRoomDirtyUI();
    renderRoomView();
  }

  function makeUniqueFurnId(room, baseId) {
    const existing = new Set((room.furniture || []).map((x) => x.id));
    const clean = String(baseId || "mueble").replace(/_\d+$/, "");
    let n = 2;
    while (existing.has(clean + "_" + n)) n++;
    return clean + "_" + n;
  }

  function duplicateSelectedFurn() {
    const room = getActiveRoom();
    const f = getSelectedFurn();
    if (!room || !f) return;
    pushRoomUndo(roomSnapshotStr());
    const clone = JSON.parse(JSON.stringify(f));
    clone.id = makeUniqueFurnId(room, f.id || f.kind);
    const [fw, fd] = getFurnFootprint(f);
    if (Number(f.x) < 1.2 && Number(f.y) + fd + 0.35 < room.height - 0.3) {
      clone.y = Math.round((Number(f.y) + Math.max(0.8, fd + 0.35)) * 100) / 100;
    } else if (Number(f.x) + fw + 0.35 < room.width - 0.3) {
      clone.x = Math.round((Number(f.x) + Math.max(0.8, fw + 0.35)) * 100) / 100;
    } else {
      clone.x = Math.round(clampRoomCoord(Number(f.x) + 0.5, room.width) * 100) / 100;
      clone.y = Math.round(clampRoomCoord(Number(f.y) + 0.5, room.height) * 100) / 100;
    }
    room.furniture.push(clone);
    selectedEntity = { type: "furn", idx: room.furniture.length - 1 };
    updateRoomDirtyUI();
    renderRoomView();
    toast("Mueble duplicado: " + clone.id);
  }

  function deleteSelectedFurn() {
    const room = getActiveRoom();
    const f = getSelectedFurn();
    if (!room || !f) return;
    pushRoomUndo(roomSnapshotStr());
    room.furniture.splice(selectedEntity.idx, 1);
    const nextIdx = Math.min(selectedEntity.idx, room.furniture.length - 1);
    selectedEntity = nextIdx >= 0 ? { type: "furn", idx: nextIdx } : null;
    updateRoomDirtyUI();
    renderRoomView();
    toast("Mueble eliminado de la sala.");
  }

  function applyRoomUndo() {
    if (!roomUndoStack.length || !roomsData) return;
    roomRedoStack.push(roomSnapshotStr());
    restoreRoomSnapshot(roomUndoStack.pop());
    selectedEntity = null;
    updateRoomDirtyUI();
    renderRoomView();
  }
  function applyRoomRedo() {
    if (!roomRedoStack.length || !roomsData) return;
    roomUndoStack.push(roomSnapshotStr());
    restoreRoomSnapshot(roomRedoStack.pop());
    selectedEntity = null;
    updateRoomDirtyUI();
    renderRoomView();
  }

  function exportRoomsJsonOffline() {
    if (!roomsData) return;
    const blob = new Blob([JSON.stringify(roomsData.rooms_cfg, null, 2) + "\n"], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "rooms.json";
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
    toast("Descargado rooms.json (para guardar directo usa abrir-editor.bat).");
  }

  async function saveRoomsToDisk() {
    if (!roomsData) return;
    if (!serverOnline) {
      toast("Modo offline: abre el editor con abrir-editor.bat para guardar directo, o usa ⬇ JSON.");
      return;
    }
    btnRoomSave.disabled = true;
    try {
      const res = await fetch("/api/rooms/save", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          rooms_cfg: roomsData.rooms_cfg,
          npc_placements: roomsData.npc_placements || [],
        }),
      });
      const data = await res.json();
      if (!res.ok || !data.ok) throw new Error(data.error || "Error al guardar (¿reiniciaste abrir-editor.bat?)");
      roomsOrigJson = roomSnapshotStr();
      updateRoomDirtyUI();
      toast("Guardado en rooms.json y npcs.json (" + data.furniture_count + " muebles, " + (data.npcs_updated || 0) + " NPCs).");
    } catch (err) {
      toast("Error al guardar: " + err.message);
    } finally {
      btnRoomSave.disabled = false;
    }
  }

  function handleRoomKeydown(e) {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "s") { e.preventDefault(); saveRoomsToDisk(); return true; }
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "z") { e.preventDefault(); e.shiftKey ? applyRoomRedo() : applyRoomUndo(); return true; }
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "y") { e.preventDefault(); applyRoomRedo(); return true; }
    if (e.ctrlKey || e.metaKey || e.altKey) return false;
    const k = e.key.toLowerCase();
    const step = Number(roomSnapSelect.value || 0.1) * (e.shiftKey ? 2 : 1);
    if (k === "r" || k === "f") { e.preventDefault(); flipOrRotateSelected(); return true; }
    if (k === "d") { e.preventDefault(); duplicateSelectedFurn(); return true; }
    if (e.key === "Delete" || e.key === "Backspace") { e.preventDefault(); deleteSelectedFurn(); return true; }
    if (e.key === "ArrowUp") { e.preventDefault(); nudgeSelectedEntity(0, -step); return true; }
    if (e.key === "ArrowDown") { e.preventDefault(); nudgeSelectedEntity(0, step); return true; }
    if (e.key === "ArrowLeft") { e.preventDefault(); nudgeSelectedEntity(-step, 0); return true; }
    if (e.key === "ArrowRight") { e.preventDefault(); nudgeSelectedEntity(step, 0); return true; }
    return false;
  }

  function renderArfPreview() {
    const ctx = arfPreviewCanvas.getContext("2d");
    ctx.clearRect(0, 0, arfPreviewCanvas.width, arfPreviewCanvas.height);
    const sp = getFurnSprite(arfKind.value, arfFlipX.checked);
    if (!sp) return;
    ctx.imageSmoothingEnabled = false;
    const scale = Math.min(116 / Math.max(1, sp.w), 116 / Math.max(1, sp.h), 2);
    const dw = Math.round(sp.w * scale), dh = Math.round(sp.h * scale);
    ctx.drawImage(sp.canvas, Math.round((128 - dw) / 2), Math.round((128 - dh) / 2), dw, dh);
  }

  // Eventos del editor de habitaciones
  roomSelect.addEventListener("change", async () => {
    activeRoomId = roomSelect.value;
    selectedEntity = null;
    if (!roomBgCache.has(activeRoomId)) await fetchRoomBg(activeRoomId, getActiveRoom());
    renderRoomView();
  });
  roomFurnSearch.addEventListener("input", renderRoomFurnList);
  roomZoomSelect.addEventListener("change", renderRoomCanvas);
  chkRoomGrid.addEventListener("change", renderRoomCanvas);
  chkRoomHitbox.addEventListener("change", renderRoomCanvas);
  chkRoomDoors.addEventListener("change", renderRoomCanvas);
  chkRoomNpcs.addEventListener("change", renderRoomCanvas);
  btnRoomUndo.addEventListener("click", applyRoomUndo);
  btnRoomRedo.addEventListener("click", applyRoomRedo);
  btnRoomExportJson.addEventListener("click", exportRoomsJsonOffline);
  btnRoomReload.addEventListener("click", () => {
    if (roomsData && roomSnapshotStr() !== roomsOrigJson && !confirm("¿Descartar los cambios sin guardar en habitaciones y recargar?")) return;
    if (serverOnline) loadRoomsFromServer(true);
    else { initRoomsFromEmbedded(); fetchRoomBg(activeRoomId, getActiveRoom()).then(renderRoomView); }
  });
  btnRoomSave.addEventListener("click", saveRoomsToDisk);
  btnRoomFlip.addEventListener("click", flipOrRotateSelected);
  btnRoomFlipBig.addEventListener("click", flipOrRotateSelected);
  btnRaRotate.addEventListener("click", flipOrRotateSelected);
  btnRoomDupTop.addEventListener("click", duplicateSelectedFurn);
  btnRoomDupInsp.addEventListener("click", duplicateSelectedFurn);
  btnRoomDelTop.addEventListener("click", deleteSelectedFurn);
  btnRoomDelInsp.addEventListener("click", deleteSelectedFurn);

  btnRfYMinus.addEventListener("click", () => nudgeSelectedEntity(0, -Number(roomSnapSelect.value || 0.1)));
  btnRfYPlus.addEventListener("click", () => nudgeSelectedEntity(0, Number(roomSnapSelect.value || 0.1)));
  btnRfXMinus.addEventListener("click", () => nudgeSelectedEntity(-Number(roomSnapSelect.value || 0.1), 0));
  btnRfXPlus.addEventListener("click", () => nudgeSelectedEntity(Number(roomSnapSelect.value || 0.1), 0));
  btnRaYMinus.addEventListener("click", () => nudgeSelectedEntity(0, -Number(roomSnapSelect.value || 0.1)));
  btnRaYPlus.addEventListener("click", () => nudgeSelectedEntity(0, Number(roomSnapSelect.value || 0.1)));
  btnRaXMinus.addEventListener("click", () => nudgeSelectedEntity(-Number(roomSnapSelect.value || 0.1), 0));
  btnRaXPlus.addEventListener("click", () => nudgeSelectedEntity(Number(roomSnapSelect.value || 0.1), 0));

  raRoom.addEventListener("change", () => {
    const npc = getSelectedNpc(); if (!npc) return;
    pushRoomUndo(roomSnapshotStr());
    npc.room = raRoom.value;
    const dest = roomsData.rooms_cfg.rooms[npc.room];
    if (dest) {
      npc.x = Math.min(npc.x, dest.width - 0.8);
      npc.y = Math.min(npc.y, dest.height - 0.8);
    }
    selectedEntity = null;
    updateRoomDirtyUI();
    renderRoomView();
    toast(npc.name + " movido a " + npc.room);
  });
  raX.addEventListener("change", () => {
    const room = getActiveRoom(); if (!room) return;
    const npc = getSelectedNpc(), sp = getSelectedSpawn();
    if (!npc && !sp) return;
    pushRoomUndo(roomSnapshotStr());
    const v = Math.round(clampRoomCoord(Number(raX.value || 0), room.width) * 100) / 100;
    if (npc) npc.x = v; else sp.x = v;
    updateRoomDirtyUI(); renderRoomView();
  });
  raY.addEventListener("change", () => {
    const room = getActiveRoom(); if (!room) return;
    const npc = getSelectedNpc(), sp = getSelectedSpawn();
    if (!npc && !sp) return;
    pushRoomUndo(roomSnapshotStr());
    const v = Math.round(clampRoomCoord(Number(raY.value || 0), room.height) * 100) / 100;
    if (npc) npc.y = v; else sp.y = v;
    updateRoomDirtyUI(); renderRoomView();
  });
  raFacing.addEventListener("change", () => {
    const npc = getSelectedNpc(); if (!npc) return;
    pushRoomUndo(roomSnapshotStr());
    npc.facing = raFacing.value;
    updateRoomDirtyUI(); renderRoomView();
  });

  rfId.addEventListener("change", () => {
    const room = getActiveRoom(); const f = getSelectedFurn();
    if (!room || !f) return;
    const nv = rfId.value.trim();
    if (!nv || room.furniture.some((x, i) => i !== selectedEntity.idx && x.id === nv)) {
      toast("ID inválido o duplicado en esta sala.");
      rfId.value = f.id; return;
    }
    pushRoomUndo(roomSnapshotStr());
    f.id = nv; updateRoomDirtyUI(); renderRoomFurnList();
  });
  rfKind.addEventListener("change", () => {
    const f = getSelectedFurn(); if (!f) return;
    pushRoomUndo(roomSnapshotStr());
    f.kind = rfKind.value; updateRoomDirtyUI(); renderRoomView();
  });
  rfLabel.addEventListener("change", () => {
    const f = getSelectedFurn(); if (!f) return;
    pushRoomUndo(roomSnapshotStr());
    f.label = rfLabel.value.trim() || f.id; updateRoomDirtyUI(); renderRoomFurnList();
  });
  rfX.addEventListener("change", () => {
    const room = getActiveRoom(); const f = getSelectedFurn(); if (!room || !f) return;
    pushRoomUndo(roomSnapshotStr());
    f.x = Math.round(clampRoomCoord(Number(rfX.value || 0), room.width) * 100) / 100;
    updateRoomDirtyUI(); renderRoomView();
  });
  rfY.addEventListener("change", () => {
    const room = getActiveRoom(); const f = getSelectedFurn(); if (!room || !f) return;
    pushRoomUndo(roomSnapshotStr());
    f.y = Math.round(clampRoomCoord(Number(rfY.value || 0), room.height) * 100) / 100;
    updateRoomDirtyUI(); renderRoomView();
  });
  rfAction.addEventListener("change", () => {
    const f = getSelectedFurn(); if (!f) return;
    pushRoomUndo(roomSnapshotStr());
    const v = rfAction.value.trim();
    if (v) f.action = v; else delete f.action;
    updateRoomDirtyUI();
  });
  rfMessage.addEventListener("change", () => {
    const f = getSelectedFurn(); if (!f) return;
    pushRoomUndo(roomSnapshotStr());
    const v = rfMessage.value.trim();
    if (v) f.message = v; else delete f.message;
    updateRoomDirtyUI();
  });

  btnRoomAddDeco.addEventListener("click", async () => {
    const room = getActiveRoom(); if (!room || !room.has_walls) return;
    pushRoomUndo(roomSnapshotStr());
    if (!Array.isArray(room.wall_decos)) room.wall_decos = [];
    room.wall_decos.push({ side: "north", pos: Math.round(room.width * 5) / 10, kind: "poster", color: [86, 178, 212] });
    await fetchRoomBg(activeRoomId, room);
    updateRoomDirtyUI();
    renderRoomView();
  });

  btnRoomAddFurn.addEventListener("click", () => {
    if (!getActiveRoom()) return;
    populateKindSelects();
    const meta = getFurnItem(arfKind.value);
    arfLabel.value = meta ? meta.name : arfKind.value;
    arfFlipX.checked = false;
    addRoomFurnModal.classList.remove("hidden");
    renderArfPreview();
  });
  arfKind.addEventListener("change", () => {
    const meta = getFurnItem(arfKind.value);
    if (meta) arfLabel.value = meta.name;
    renderArfPreview();
  });
  arfFlipX.addEventListener("change", renderArfPreview);
  btnCloseAddRoomFurnModal.addEventListener("click", () => addRoomFurnModal.classList.add("hidden"));
  btnCancelAddRoomFurnModal.addEventListener("click", () => addRoomFurnModal.classList.add("hidden"));
  btnSubmitAddRoomFurn.addEventListener("click", () => {
    const room = getActiveRoom(); if (!room) return;
    const kind = arfKind.value;
    if (!kind) return;
    pushRoomUndo(roomSnapshotStr());
    const newFurn = {
      id: makeUniqueFurnId(room, activeRoomId + "_" + kind),
      kind,
      label: arfLabel.value.trim() || kind,
      x: Math.round((room.width * 0.5) * 10) / 10,
      y: Math.round((room.height * 0.5) * 10) / 10,
      blocks: [[Math.floor(room.width * 0.5), Math.floor(room.height * 0.5)]],
    };
    if (arfFlipX.checked) newFurn.flip_x = true;
    room.furniture.push(newFurn);
    selectedEntity = { type: "furn", idx: room.furniture.length - 1 };
    addRoomFurnModal.classList.add("hidden");
    updateRoomDirtyUI();
    renderRoomView();
    toast("Mueble agregado: " + newFurn.label);
  });

  // Mouse drag en el canvas isométrico (muebles, NPCs y spawns)
  roomCanvas.addEventListener("mousedown", (e) => {
    if (e.button !== 0) return;
    const room = getActiveRoom(); const bg = roomBgCache.get(activeRoomId);
    if (!room || !bg) return;
    const [mx, my] = getRoomCanvasPoint(e);
    const hit = hitTestRoomEntity(mx, my);
    selectedEntity = hit;
    if (hit) {
      const [gx, gy] = isoToGrid(mx, my, bg.ox, bg.oy);
      let ex = 0, ey = 0;
      if (hit.type === "furn") { const f = room.furniture[hit.idx]; ex = Number(f.x); ey = Number(f.y); }
      else if (hit.type === "npc") { const n = getSelectedNpc(); ex = Number(n.x); ey = Number(n.y); }
      else if (hit.type === "spawn") { const s = getSelectedSpawn(); ex = s.x; ey = s.y; }
      roomDragging = {
        entity: hit,
        offX: gx - ex,
        offY: gy - ey,
        moved: false,
        beforeSnap: roomSnapshotStr(),
      };
      roomCanvas.classList.add("dragging");
    }
    renderRoomView();
  });

  window.addEventListener("mousemove", (e) => {
    if (studioSection !== "rooms") return;
    const room = getActiveRoom(); const bg = roomBgCache.get(activeRoomId);
    if (!room || !bg) return;
    const [mx, my] = getRoomCanvasPoint(e);
    const [gx, gy] = isoToGrid(mx, my, bg.ox, bg.oy);
    roomCursorCoords.textContent = "Tile: (" + gx.toFixed(2) + ", " + gy.toFixed(2) + ")";
    if (!roomDragging) return;
    const step = Number(roomSnapSelect.value || 0.1);
    const nx = Math.round(clampRoomCoord(snapCoord(gx - roomDragging.offX, step), room.width) * 100) / 100;
    const ny = Math.round(clampRoomCoord(snapCoord(gy - roomDragging.offY, step), room.height) * 100) / 100;
    const ent = roomDragging.entity;
    if (ent.type === "furn") {
      const f = room.furniture[ent.idx]; if (!f) return;
      if (nx !== f.x || ny !== f.y) {
        f.x = nx; f.y = ny; roomDragging.moved = true;
        rfX.value = f.x.toFixed(2); rfY.value = f.y.toFixed(2);
        renderRoomCanvas();
      }
    } else if (ent.type === "npc") {
      const n = (roomsData.npc_placements || []).find((p) => p.key === ent.key); if (!n) return;
      if (nx !== n.x || ny !== n.y) {
        n.x = nx; n.y = ny; roomDragging.moved = true;
        raX.value = n.x.toFixed(2); raY.value = n.y.toFixed(2);
        renderRoomCanvas();
      }
    } else if (ent.type === "spawn") {
      const s = getRoomPlayerSpawns(activeRoomId).find((x) => x.id === ent.id); if (!s) return;
      if (nx !== s.x || ny !== s.y) {
        s.x = nx; s.y = ny; roomDragging.moved = true;
        raX.value = s.x.toFixed(2); raY.value = s.y.toFixed(2);
        renderRoomCanvas();
      }
    }
  });

  window.addEventListener("mouseup", () => {
    if (!roomDragging) return;
    const wasMoved = roomDragging.moved;
    const snap = roomDragging.beforeSnap;
    roomDragging = null;
    roomCanvas.classList.remove("dragging");
    if (wasMoved) {
      pushRoomUndo(snap);
      renderRoomView();
    }
  });
