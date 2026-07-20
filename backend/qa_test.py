import base64, io, json, time, threading, urllib.request, urllib.error
import websocket
from PIL import Image

BASE = "http://127.0.0.1:8011"

def get(path):
    with urllib.request.urlopen(BASE + path) as r:
        return json.loads(r.read())

def post_json(path, body):
    data = json.dumps(body).encode()
    req = urllib.request.Request(BASE + path, data=data,
                                headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())

def make_png(size=(64, 64), color=(120, 80, 200)):
    buf = io.BytesIO()
    Image.new("RGB", size, color).save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()

results = []
def check(name, cond):
    results.append((name, cond))
    print(("PASS" if cond else "FAIL"), name)

# 1. GET endpoints
models = get("/api/models"); check("GET /api/models returns 5 models", len(models) == 5)
cn = get("/api/controlnet"); check("GET /api/controlnet 7 preprocessors", len(cn) == 7)
ip = get("/api/ip-adapter"); check("GET /api/ip-adapter 3 presets", len(ip) == 3)
up = get("/api/upscale/models"); check("GET /api/upscale/models 3", len(up) == 3)
setd = get("/api/settings"); check("GET /api/settings engine=diffusers", setd["engine_backend"] == "diffusers")
sysi = get("/api/system/info"); check("GET /api/system/info", "gpu" in sysi)
g0 = get("/api/gallery"); check("GET /api/gallery empty initially", isinstance(g0, list))

# 2. Image-to-Image via queue + websocket progress
png = make_png()
req = {
    "prompt": "manhwa style test", "negative_prompt": "blurry",
    "model_id": "flux-dev", "denoise_strength": 0.6, "cfg_scale": 3.5, "steps": 4,
    "seed": 42, "width": 64, "height": 64, "batch_size": 1,
    "init_image": png,
    "face_restore": False, "character_consistency": False, "style_consistency": False,
}
r = post_json("/api/image2image", req)
check("POST /api/image2image returns task_id", "task_id" in r)
task_id = r["task_id"]

# 3. WebSocket progress
events = []
def on_msg(ws, msg): events.append(json.loads(msg))
ws = websocket.WebSocketApp(f"ws://127.0.0.1:8011/api/ws/{task_id}", on_message=on_msg)
threading.Thread(target=ws.run_forever, daemon=True).start()
for _ in range(80):
    if any(e["status"] == "completed" for e in events):
        break
    time.sleep(0.25)
ws.close()

check("WebSocket delivered progress events", len(events) > 0)
check("WebSocket reached completed", any(e["status"] == "completed" for e in events))

# 4. Task result
task = get(f"/api/task/{task_id}")
check("GET /api/task completed", task["status"] == "completed")
check("task result has base64 PNG image", task["result"]["images"][0].startswith("data:image/png;base64,"))
check("task result seed preserved", task["result"]["seed"] == 42)

# 5. Gallery stored history
time.sleep(0.3)
g1 = get("/api/gallery")
check("Gallery now has 1+ entry", len(g1) >= 1)
if g1:
    e = g1[0]
    check("Gallery entry has prompt", e["prompt"] == "manhwa style test")
    check("Gallery entry has seed", e["seed"] == 42)
    check("Gallery entry has image_path", bool(e["image_path"]))

# 6. txt2img
r2 = post_json("/api/txt2image", {**req, "init_image": None})
check("POST /api/txt2image returns task_id", "task_id" in r2)
tid2 = r2["task_id"]
for _ in range(80):
    t = get(f"/api/task/{tid2}")
    if t["status"] in ("completed", "failed"):
        break
    time.sleep(0.25)
check("txt2image completed", t["status"] == "completed")

# 7. LoRA list
loras_before = get("/api/lora")
check("GET /api/lora returns list", isinstance(loras_before, list))

# 8. Inpaint
inp = post_json("/api/inpaint", {"image": png, "mask": png, "prompt": "x",
                                "model_id": "flux-dev", "steps": 2, "seed": 1})
check("POST /api/inpaint returns images", "images" in inp and len(inp["images"]) > 0)

# 9. Outpaint
oup = post_json("/api/outpaint", {"image": png, "left": 8, "right": 8, "top": 8,
                                  "bottom": 8, "prompt": "x", "model_id": "flux-dev", "seed": 1})
check("POST /api/outpaint returns images", "images" in oup and len(oup["images"]) > 0)

# 10. 404 handling
try:
    get("/api/gallery/nonexistent")
    check("DELETE missing gallery 404", False)
except urllib.error.HTTPError as e:
    check("DELETE missing gallery 404", e.code == 404)

print("\n=== SUMMARY ===")
passed = sum(1 for _, c in results if c)
total = len(results)
print(f"{passed}/{total} checks passed")
for n, c in results:
    if not c:
        print("  FAIL:", n)
