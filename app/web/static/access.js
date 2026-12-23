let accessState = {admin: false, csrf: null, viewer_auth_required: true};
let accessReady = false;

function updateAccessUI() {
  const admin = accessState.admin;
  document.body.classList.toggle("visitor-mode", !admin);
  document.getElementById("accessStatus").textContent = admin ? "Administrator" : "Visitor";
  document.getElementById("loginForm").hidden = admin;
  document.getElementById("logoutBtn").hidden = !admin;
  const remember = document.getElementById("rememberDeviceBtn");
  remember.hidden = !admin;
  remember.setAttribute("aria-pressed", String(Boolean(accessState.remembered)));
  remember.textContent = accessState.remembered ? "Stop remembering this device" : "Remember this device for 30 days";
  document.getElementById("devicePanel").hidden = !admin;
  document.getElementById("mediaPanel").hidden = !admin;
  if (!admin) document.getElementById("mediaRows").replaceChildren();
  document.querySelectorAll("#rightPane input, #rightPane select, #rightPane textarea, #rightPane button, #ingestToggleBtn, #recordToggleBtn, #snapshotBtn, #expandSettingsBtn, #shutdownBtn")
    .forEach(el => { el.disabled = !admin; });
  document.querySelector(".logs-box").hidden = !admin;
  const canView = admin || !accessState.viewer_auth_required;
  const live = document.getElementById("live");
  live.hidden = !canView;
  document.getElementById("frameState").hidden = !canView;
  document.getElementById("liveLocked").hidden = canView;
  if (canView && !live.getAttribute("src")) live.src = "/stream";
  if (!canView) {
    live.removeAttribute("src");
    document.getElementById("status_readable").textContent = "Privacy mode — administrator login required.";
  }
  document.getElementById("accessStatus").textContent += accessState.viewer_auth_required ? " · Privacy mode" : " · Default mode";
}

async function refreshAccess() {
  try {
    const response = await fetch("/api/auth/status", {cache: "no-store"});
    if (!response.ok) throw new Error("Access check failed");
    const next = await response.json();
    if (accessReady && accessState.admin && !next.admin) {
      location.reload(); // Remove formerly visible private configuration and event data.
      return;
    }
    accessState = next;
    accessReady = true;
    updateAccessUI();
  } catch (_) {
    document.getElementById("accessMessage").textContent = "Server unavailable. Reconnect to check access.";
  }
}

function cameraSummary(camera, expanded = false) {
  if (!camera) return "Paired · No active session";
  const states = {stopped: "Stopped", lost: "Last contact lost", ingest_off: "Ingest off",
    online: "Online · No new frames", live: "Live", stale: "No new frames"};
  const info = [states[camera.status]];
  const d = camera.details;
  if (d) {
    info.push(d.lens === "front" ? "Front" : "Rear", d.interactive ? "Screen on" : "Screen off");
    if (d.battery != null) info.push(d.battery + "%");
    if (d.charging != null) info.push(d.charging ? "Charging" : "On battery");
    if (expanded) info.push("CamFlow " + d.app, d.background ? "Background allowed" : "Foreground only");
  } else if (camera.status !== "stopped") info.push("Device details unavailable");
  const errors = {network: "Check connection", camera: "Camera unavailable", permission: "Check permissions",
    encoding: "Encoding failed", timeout: "Retry timed out", ingest_off: "Waiting for Ingest", server: "Check PC"};
  if (camera.error && camera.status !== "live" && camera.status !== "ingest_off") info.push(errors[camera.error]);
  if (expanded || camera.status === "lost") info.push("Last seen " + camera.last_seen_sec + "s ago");
  if (expanded && camera.frame_age_sec != null) {
    info.push("Last frame " + camera.frame_age_sec + "s ago", camera.frame_size, camera.fps + " fps");
  }
  if (camera.shared) info.push("Multiple phones sharing this stream");
  return info.join(" · ");
}

let pairingTimer;
function displayPairing(result) {
  clearInterval(pairingTimer);
  const qr = document.getElementById("pairingQR");
  const message = document.getElementById("pairingCode");
  const select = document.getElementById("pairingAddress");
  const addresses = result?.addresses || [];
  document.getElementById("pairingAddressLabel").hidden = addresses.length < 2;
  select.replaceChildren(...addresses.map(address => new Option(address, address)));
  select.value = result?.address || "";
  qr.hidden = true;
  qr.removeAttribute("src");
  if (!result?.code) {
    message.textContent = result?.error || "Could not generate a code.";
    return;
  }
  if (result.qr) {
    qr.src = "data:image/png;base64," + result.qr;
    qr.hidden = false;
  }
  const expires = Date.now() + result.expires_in * 1000;
  function update() {
    const seconds = Math.ceil((expires - Date.now()) / 1000);
    if (seconds <= 0) return displayPairing({error: "Code expired. Select Add CamFlow to try again."});
    const time = Math.floor(seconds / 60) + ":" + String(seconds % 60).padStart(2, "0");
    message.textContent = [result.address, result.code, "One use", time + " remaining"].filter(Boolean).join(" · ");
  }
  pairingTimer = setInterval(update, 1000);
  update();
}

async function refreshDevices() {
  if (!accessState.admin) return;
  const r = await fetchJson("/api/devices");
  const list = document.getElementById("deviceList");
  list.replaceChildren();
  if (r.json?.devices?.length === 0) {
    list.textContent = "No phones paired with this server. Select Add CamFlow to pair a phone.";
  }
  for (const device of r.json?.devices || []) {
    const row = document.createElement("p");
    const name = document.createElement("strong");
    name.textContent = device.name;
    row.append(name, " · " + cameraSummary(device.camera, true) + " ");
    const button = document.createElement("button");
    button.textContent = "Revoke";
    button.onclick = async () => {
      if (!confirm("Revoke this camera's upload access?")) return;
      await fetchJson("/api/devices/" + encodeURIComponent(device.id), {method: "DELETE"});
      await refreshDevices();
    };
    row.append(button);
    list.append(row);
  }
}

document.addEventListener("DOMContentLoaded", async () => {
  document.getElementById("loginForm").onsubmit = async event => {
    event.preventDefault();
    const input = document.getElementById("adminToken");
    try {
      const r = await fetchJson("/api/auth/login", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({token: input.value})});
      input.value = "";
      if (r.status !== 200) {
        document.getElementById("accessMessage").textContent = r.json?.error || "Login failed";
        return;
      }
      await refreshAccess();
      document.getElementById("accessPanel").open = false;
      await refreshConfigForm();
      await refreshDevices();
      document.getElementById("accessMessage").textContent = "Signed in. To stay signed in after closing, remember this device. Use this only on devices you trust.";
    } catch (_) { document.getElementById("accessMessage").textContent = "Cannot reach server."; }
  };
  document.getElementById("rememberDeviceBtn").onclick = async event => {
    const button = event.currentTarget;
    const message = document.getElementById("accessMessage");
    button.disabled = true;
    try {
      const r = await fetchJson("/api/auth/remember", {method: "POST", headers: {"Content-Type": "application/json"},
        body: JSON.stringify({remember: !accessState.remembered})});
      if (r.status !== 200) {
        message.textContent = r.json?.error || "Could not update remembered sign-in.";
        return;
      }
      accessState.remembered = r.json.remembered;
      updateAccessUI();
      message.textContent = r.json.remembered
        ? "This browser will stay signed in for 30 days. Log out to end its session."
        : "This browser is no longer remembered. The current session is valid for up to 8 hours.";
    } catch (_) { message.textContent = "Cannot reach server."; }
    finally { button.disabled = false; }
  };
  document.getElementById("logoutBtn").onclick = async () => {
    const r = await fetchJson("/api/auth/logout", {method: "POST"});
    if (r.status === 200) location.reload();
  };
  const button = document.getElementById("pairingBtn");
  const address = document.getElementById("pairingAddress");
  async function generatePairing() {
    button.disabled = address.disabled = true;
    const options = {method: "POST"};
    if (address.value) {
      options.headers = {"Content-Type": "application/json"};
      options.body = JSON.stringify({address: address.value});
    }
    displayPairing({error: "Generating code…"});
    try {
      const r = await fetchJson("/api/devices/pairing-code", options);
      displayPairing(r.json);
    } catch (_) { displayPairing(null); }
    finally { button.disabled = address.disabled = false; }
  }
  button.onclick = address.onchange = generatePairing;
  await refreshAccess();
  if (accessState.admin) { await refreshConfigForm(); await refreshDevices(); }
  await refreshStatusOnly();
  setInterval(refreshAccess, 3000);
  setInterval(() => { if (document.getElementById("accessPanel").open) refreshDevices(); }, 3000);
  document.getElementById("accessPanel").addEventListener("toggle", refreshDevices);
});
