// Entry points for agents that run the Unity Editor without a window (-batchmode) on the self-hosted runner
// (2026-11-27). Call them with tools/unity/unity.ps1. Each method ends the Editor with exit code 0 (success) or 1.
//   AgentTools.Ping          opens the project (imports and compiles), prints the version and the scenes.
//   AgentTools.CaptureEdit   renders a scene in edit mode to a PNG.
//   AgentTools.CapturePlay   enters play mode, waits, then renders the main camera to a PNG.
//     Battle options for CapturePlay: -agentDefenders "machine_gun:60:350,rifle_squad:140:350" places defenders,
//     -agentWave starts that many waves (default 0), -agentTimeScale speeds up the battle (default 1).
//     -agentDemoWave <number> selects a wave from the WebGL demo data for a capture.
//   AgentTools.Showroom      lays out PNG sprites (pixel-perfect) on a background and renders a phone-size PNG.
//     -agentImages <folder of PNGs> -agentBackground <png, optional> -agentScale <screen px per sprite px, default 3>
//     -agentOut <png> -agentWidth 1080 -agentHeight 2340. Sprites are placed left to right, top to bottom, in name order.
// Arguments: -agentScene Assets/Scenes/SampleScene.unity  -agentOut <png path>  -agentWait <seconds>
//            -agentWidth 1280  -agentHeight 720
using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class AgentTools
{
    static string Arg(string name, string fallback)
    {
        string[] a = Environment.GetCommandLineArgs();
        for (int i = 0; i < a.Length - 1; i++)
            if (a[i] == name) return a[i + 1];
        return fallback;
    }

    static int ArgInt(string name, int fallback) => int.TryParse(Arg(name, ""), out int v) ? v : fallback;

    public static void Ping()
    {
        Debug.Log("[AgentTools] Unity " + Application.unityVersion + ", project " + Application.dataPath);
        foreach (var s in EditorBuildSettings.scenes) Debug.Log("[AgentTools] scene in build: " + s.path);
        foreach (string guid in AssetDatabase.FindAssets("t:Scene", new[] { "Assets" }))
            Debug.Log("[AgentTools] scene: " + AssetDatabase.GUIDToAssetPath(guid));
        EditorApplication.Exit(0);
    }

    public static void BuildWebGL()
    {
        try
        {
            if (!BuildPipeline.IsBuildTargetSupported(BuildTargetGroup.WebGL, BuildTarget.WebGL))
                throw new InvalidOperationException("Install WebGL Build Support for this Unity version.");
            PlayerSettings.WebGL.compressionFormat = WebGLCompressionFormat.Gzip;
            PlayerSettings.WebGL.decompressionFallback = true;
            string output = Path.GetFullPath(Path.Combine(Application.dataPath, "../../build/webgl-demo"));
            if (Directory.Exists(output)) Directory.Delete(output, true);
            Directory.CreateDirectory(output);
            string[] scenes = Array.ConvertAll(Array.FindAll(EditorBuildSettings.scenes, s => s.enabled), s => s.path);
            var report = BuildPipeline.BuildPlayer(scenes, output, BuildTarget.WebGL, BuildOptions.None);
            if (report.summary.result != UnityEditor.Build.Reporting.BuildResult.Succeeded)
                throw new InvalidOperationException("WebGL build failed: " + report.summary.result);
            Debug.Log("[AgentTools] WebGL build: " + output + ", bytes: " + report.summary.totalSize);
            EditorApplication.Exit(0);
        }
        catch (Exception e)
        {
            Debug.LogError("[AgentTools] " + e);
            EditorApplication.Exit(1);
        }
    }

    public static void CaptureEdit()
    {
        try
        {
            EditorSceneManager.OpenScene(Arg("-agentScene", "Assets/Scenes/SampleScene.unity"));
            Save(FindCamera(), Arg("-agentOut", "capture.png"));
            EditorApplication.Exit(0);
        }
        catch (Exception e)
        {
            Debug.LogError("[AgentTools] " + e);
            EditorApplication.Exit(1);
        }
    }

    static double playStart;
    static float waitSeconds;

    public static void CapturePlay()
    {
        try
        {
            EditorSceneManager.OpenScene(Arg("-agentScene", "Assets/Scenes/SampleScene.unity"));
            waitSeconds = ArgInt("-agentWait", 5);
            playStart = -1;
            battleSet = false;
            EditorApplication.update += PlayTick;
            EditorApplication.EnterPlaymode();
        }
        catch (Exception e)
        {
            Debug.LogError("[AgentTools] " + e);
            EditorApplication.Exit(1);
        }
    }

    static bool battleSet;

    // Starts a battle in the PlaytestView by reflection, so that a capture shows units (2026-11-27).
    static void SetUpBattle()
    {
        battleSet = true;
        Type viewType = null;
        foreach (var asm in AppDomain.CurrentDomain.GetAssemblies())
        {
            viewType = asm.GetType("Treeline.Game.PlaytestView");
            if (viewType != null) break;
        }
        if (viewType == null) { Debug.Log("[AgentTools] no PlaytestView"); return; }
        var view = UnityEngine.Object.FindFirstObjectByType(viewType);
        if (view == null) { Debug.Log("[AgentTools] PlaytestView not in the scene"); return; }
        var flags = System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Public;
        object run = viewType.GetField("run", flags)?.GetValue(view);
        string defs = Arg("-agentDefenders", "");
        if (run != null && defs.Length > 0)
        {
            var place = run.GetType().GetMethod("Place");
            foreach (string d in defs.Split(','))
            {
                string[] p = d.Split(':');
                if (p.Length < 3 || place == null) continue;
                object[] a = { p[0], float.Parse(p[1], System.Globalization.CultureInfo.InvariantCulture),
                               float.Parse(p[2], System.Globalization.CultureInfo.InvariantCulture), null, null };
                object ok = place.Invoke(run, a);
                Debug.Log("[AgentTools] place " + d + ": " + ok + " " + a[4]);
            }
        }
        int waves = ArgInt("-agentWave", 0);
        var start = viewType.GetMethod("StartNextWave", flags);
        int demoWave = ArgInt("-agentDemoWave", 0);
        if (demoWave > 0 && run != null && start != null)
        {
            var data = Resources.Load<TextAsset>("DemoData/waves");
            var planType = run.GetType().Assembly.GetType("Treeline.Sim.WavePlan");
            object plan = planType.GetMethod("Parse").Invoke(null, new object[] { data.text });
            run.GetType().GetField("plan", flags).SetValue(run, plan);
            viewType.GetField("plan", flags).SetValue(view, plan);
            object battle = run.GetType().GetProperty("Battle").GetValue(run);
            var beginWave = battle.GetType().GetMethod("BeginWave");
            for (int i = 1; i < demoWave; i++) beginWave.Invoke(battle, null);
            start.Invoke(view, null);
            Debug.Log("[AgentTools] demo wave " + demoWave);
        }
        for (int i = 0; i < waves && start != null; i++) start.Invoke(view, null);
        float ts = 1f;
        float.TryParse(Arg("-agentTimeScale", "1"), System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out ts);
        Time.timeScale = Mathf.Max(0.1f, ts);
        Debug.Log("[AgentTools] battle set: waves " + waves + ", time scale " + Time.timeScale);
    }

    static void PlayTick()
    {
        if (!EditorApplication.isPlaying) return;
        if (playStart < 0) { playStart = EditorApplication.timeSinceStartup; ApplyArtPpm(); }
        if (!battleSet && EditorApplication.timeSinceStartup - playStart > 1.0) SetUpBattle();
        if (EditorApplication.timeSinceStartup - playStart < waitSeconds) return;
        EditorApplication.update -= PlayTick;
        int code = 0;
        try { Save(FindCamera(), Arg("-agentOut", "capture.png")); }
        catch (Exception e) { Debug.LogError("[AgentTools] " + e); code = 1; }
        EditorApplication.Exit(code);
    }

    // Direction catalog capture (2026-12-14): every attacker walks in 8 directions in play mode;
    // saves -agentFrames PNG frames to -agentOutDir (python tools/art/frames_to_gif.py makes the GIF).
    static int catalogFrame;
    static double catalogNext;

    public static void CaptureCatalog()
    {
        try
        {
            EditorSceneManager.OpenScene(Arg("-agentScene", "Assets/Scenes/SampleScene.unity"));
            playStart = -1;
            catalogFrame = -1;
            EditorApplication.update += CatalogTick;
            EditorApplication.EnterPlaymode();
        }
        catch (Exception e)
        {
            Debug.LogError("[AgentTools] " + e);
            EditorApplication.Exit(1);
        }
    }

    static void CatalogTick()
    {
        if (!EditorApplication.isPlaying) return;
        double now = EditorApplication.timeSinceStartup;
        if (playStart < 0) playStart = now;
        try
        {
            if (catalogFrame < 0)
            {
                if (now - playStart < 2.0) return;
                Type layerType = null;
                foreach (var asm in AppDomain.CurrentDomain.GetAssemblies())
                    if ((layerType = asm.GetType("Treeline.Render.BattlefieldUnitLayer")) != null) break;
                var layer = layerType == null ? null : UnityEngine.Object.FindFirstObjectByType(layerType);
                if (layer == null) throw new InvalidOperationException("No BattlefieldUnitLayer in the scene.");
                ApplyArtPpm();
                layerType.GetMethod("StartDirectionCatalog").Invoke(layer, null);
                catalogFrame = 0;
                catalogNext = now + 1.0;
                return;
            }
            if (now < catalogNext) return;
            string dir = Arg("-agentOutDir", "build/shots/catalog");
            Save(FindCamera(), Path.Combine(dir, "frame_" + catalogFrame.ToString("000") + ".png"));
            catalogFrame++;
            catalogNext = now + 0.08;
            if (catalogFrame < ArgInt("-agentFrames", 30)) return;
        }
        catch (Exception e)
        {
            Debug.LogError("[AgentTools] " + e);
            EditorApplication.update -= CatalogTick;
            EditorApplication.Exit(1);
            return;
        }
        EditorApplication.update -= CatalogTick;
        EditorApplication.Exit(0);
    }

    public static void Showroom()
    {
        try
        {
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            int w = ArgInt("-agentWidth", 1080), h = ArgInt("-agentHeight", 2340), scale = ArgInt("-agentScale", 3);
            var camGo = new GameObject("Camera");
            var cam = camGo.AddComponent<Camera>();
            cam.orthographic = true;
            cam.orthographicSize = h / 2f;              // 1 world unit = 1 screen pixel
            cam.transform.position = new Vector3(w / 2f, -h / 2f, -10f);
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(0.36f, 0.40f, 0.28f);
            cam.tag = "MainCamera";

            string bg = Arg("-agentBackground", "");
            if (bg.Length > 0 && File.Exists(bg))
            {
                Texture2D t = Load(bg);
                var go = new GameObject("Background");
                var sr = go.AddComponent<SpriteRenderer>();
                sr.sprite = Sprite.Create(t, new Rect(0, 0, t.width, t.height), new Vector2(0f, 1f), 1f);
                go.transform.localScale = new Vector3((float)w / t.width, (float)h / t.height, 1f);
                sr.sortingOrder = -100;
            }

            string dir = Arg("-agentImages", "");
            string[] files = Directory.Exists(dir) ? Directory.GetFiles(dir, "*.png") : new string[0];
            Array.Sort(files, StringComparer.Ordinal);
            float x = 40, y = -60, rowH = 0;
            foreach (string f in files)
            {
                Texture2D t = Load(f);
                float sw = t.width * scale, sh = t.height * scale;
                if (x + sw > w - 40) { x = 40; y -= rowH + 40; rowH = 0; }
                var go = new GameObject(Path.GetFileNameWithoutExtension(f));
                var sr = go.AddComponent<SpriteRenderer>();
                sr.sprite = Sprite.Create(t, new Rect(0, 0, t.width, t.height), new Vector2(0f, 1f), 1f);
                go.transform.position = new Vector3(x, y, 0f);
                go.transform.localScale = new Vector3(scale, scale, 1f);
                x += sw + 40; rowH = Mathf.Max(rowH, sh);
                Debug.Log("[AgentTools] showroom: " + f);
            }
            Save(cam, Arg("-agentOut", "showroom.png"));
            EditorApplication.Exit(0);
        }
        catch (Exception e)
        {
            Debug.LogError("[AgentTools] " + e);
            EditorApplication.Exit(1);
        }
    }

    static Texture2D Load(string path)
    {
        var t = new Texture2D(2, 2, TextureFormat.RGBA32, false);
        t.LoadImage(File.ReadAllBytes(path));
        t.filterMode = FilterMode.Point;
        t.wrapMode = TextureWrapMode.Clamp;
        return t;
    }

    static Camera FindCamera()
    {
        if (Camera.main != null) return Camera.main;
        Camera[] all = UnityEngine.Object.FindObjectsByType<Camera>(FindObjectsSortMode.None);
        if (all.Length == 0) throw new InvalidOperationException("No camera in the scene.");
        return all[0];
    }

    static void Save(Camera cam, string path)
    {
        int w = ArgInt("-agentWidth", 1280), h = ArgInt("-agentHeight", 720);
        int n = ArgInt("-agentPixel", 0);
        if (n > 0) { SavePixelPerfect(cam, path, w, h, n); return; }
        var rt = new RenderTexture(w, h, 24);
        RenderTexture old = cam.targetTexture;
        cam.targetTexture = rt;
        cam.Render();
        RenderTexture.active = rt;
        var tex = new Texture2D(w, h, TextureFormat.RGB24, false);
        tex.ReadPixels(new Rect(0, 0, w, h), 0, 0);
        tex.Apply();
        cam.targetTexture = old;
        RenderTexture.active = null;
        string full = Path.GetFullPath(path);
        Directory.CreateDirectory(Path.GetDirectoryName(full));
        File.WriteAllBytes(full, tex.EncodeToPNG());
        UnityEngine.Object.DestroyImmediate(tex);
        rt.Release();
        Debug.Log("[AgentTools] saved " + full);
    }

    // Pixel-perfect scale test (2026-12-15): render at w/n x h/n with 1 render pixel = 1 art pixel
    // (-agentArtPpm art pixels per metre), then enlarge n times with point filtering.
    // -agentCentreY moves the view centre (field metres, from the top; default: middle).
    static float ArtPpm()
    {
        float.TryParse(Arg("-agentArtPpm", "0"), System.Globalization.NumberStyles.Float,
            System.Globalization.CultureInfo.InvariantCulture, out float p);
        return p;
    }

    static void SavePixelPerfect(Camera cam, string path, int w, int h, int n)
    {
        int lw = w / n, lh = h / n;
        float ppm = ArtPpm() > 0f ? ArtPpm() : 3.975f;
        Vector3 oldPos = cam.transform.position; float oldSize = cam.orthographicSize; Rect oldRect = cam.rect;
        cam.rect = new Rect(0f, 0f, 1f, 1f);
        cam.orthographicSize = lh / (2f * ppm);
        float centreY = 0f;
        if (float.TryParse(Arg("-agentCentreY", ""), System.Globalization.NumberStyles.Float,
                System.Globalization.CultureInfo.InvariantCulture, out float cy))
            centreY = 200f - cy; // field 400 m tall, world y = 200 - field y
        cam.transform.position = new Vector3(0f, centreY, oldPos.z);
        var rt = new RenderTexture(lw, lh, 24) { filterMode = FilterMode.Point };
        RenderTexture old = cam.targetTexture;
        cam.targetTexture = rt;
        cam.Render();
        RenderTexture.active = rt;
        var low = new Texture2D(lw, lh, TextureFormat.RGB24, false);
        low.ReadPixels(new Rect(0, 0, lw, lh), 0, 0);
        low.Apply();
        cam.targetTexture = old;
        RenderTexture.active = null;
        cam.transform.position = oldPos; cam.orthographicSize = oldSize; cam.rect = oldRect;
        Color32[] src = low.GetPixels32(), dst = new Color32[w * h];
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
                dst[y * w + x] = src[Mathf.Min(lh - 1, y / n) * lw + Mathf.Min(lw - 1, x / n)];
        var tex = new Texture2D(w, h, TextureFormat.RGB24, false);
        tex.SetPixels32(dst); tex.Apply();
        string full = Path.GetFullPath(path);
        Directory.CreateDirectory(Path.GetDirectoryName(full));
        File.WriteAllBytes(full, tex.EncodeToPNG());
        UnityEngine.Object.DestroyImmediate(tex); UnityEngine.Object.DestroyImmediate(low);
        rt.Release();
        Debug.Log("[AgentTools] saved pixel-perfect x" + n + " at " + ppm + " px/m: " + full);
    }

    static void ApplyArtPpm()
    {
        float p = ArtPpm();
        if (p <= 0f) return;
        foreach (var asm in AppDomain.CurrentDomain.GetAssemblies())
        {
            var t = asm.GetType("Treeline.Render.BattlefieldUnitLayer");
            if (t == null) continue;
            t.GetField("ArtPixelsPerMetre")?.SetValue(null, p);
            Debug.Log("[AgentTools] art pixels per metre " + p);
            return;
        }
    }
}
