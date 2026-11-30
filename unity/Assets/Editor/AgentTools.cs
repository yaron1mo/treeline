// Entry points for agents that run the Unity Editor without a window (-batchmode) on the self-hosted runner
// (2026-11-27). Call them with tools/unity/unity.ps1. Each method ends the Editor with exit code 0 (success) or 1.
//   AgentTools.Ping          opens the project (imports and compiles), prints the version and the scenes.
//   AgentTools.CaptureEdit   renders a scene in edit mode to a PNG.
//   AgentTools.CapturePlay   enters play mode, waits, then renders the main camera to a PNG.
//     Battle options for CapturePlay: -agentDefenders "machine_gun:60:350,rifle_squad:140:350" places defenders,
//     -agentWave starts that many waves (default 0), -agentTimeScale speeds up the battle (default 1).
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
    static int captureFrame;
    static double nextCapture;
    static bool groupSet;

    public static void CapturePlay()
    {
        try
        {
            EditorSceneManager.OpenScene(Arg("-agentScene", "Assets/Scenes/SampleScene.unity"));
            waitSeconds = ArgInt("-agentWait", 5);
            playStart = -1;
            battleSet = false;
            groupSet = false;
            captureFrame = 0;
            nextCapture = 0;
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
        int extraBudget = ArgInt("-agentBudget", 0);
        if (run != null && extraBudget > 0)
        {
            object battle = run.GetType().GetProperty("Battle")?.GetValue(run);
            battle?.GetType().GetMethod("AddBudget")?.Invoke(battle, new object[] { (float)extraBudget });
        }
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
        for (int i = 0; i < waves && start != null; i++) start.Invoke(view, null);
        float ts = 1f;
        float.TryParse(Arg("-agentTimeScale", "1"), System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out ts);
        Time.timeScale = Mathf.Max(0.1f, ts);
        Debug.Log("[AgentTools] battle set: waves " + waves + ", time scale " + Time.timeScale);
    }

    static void PlayTick()
    {
        if (!EditorApplication.isPlaying) return;
        if (playStart < 0) playStart = EditorApplication.timeSinceStartup;
        if (!battleSet && EditorApplication.timeSinceStartup - playStart > 1.0) SetUpBattle();
        if (!groupSet && ArgInt("-agentGroup", 0) == 1 && EditorApplication.timeSinceStartup - playStart > 3.0)
        {
            var viewType = Type.GetType("Treeline.Game.PlaytestView, Treeline.Game");
            var view = viewType == null ? null : UnityEngine.Object.FindFirstObjectByType(viewType);
            var flags = System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Public;
            object run = viewType?.GetField("run", flags)?.GetValue(view);
            object battle = run?.GetType().GetProperty("Battle")?.GetValue(run);
            var attackers = battle?.GetType().GetProperty("Attackers")?.GetValue(battle) as System.Collections.IEnumerable;
            int n = 0;
            object firstAttacker = null;
            if (attackers != null) foreach (object attacker in attackers)
            {
                if (firstAttacker == null) firstAttacker = attacker;
                var type = attacker.GetType();
                type.GetField("X").SetValue(attacker, 96f + (n % 3) * 3f);
                type.GetField("Y").SetValue(attacker, 240f + (n / 3) * 3f);
                battle.GetType().GetMethod("PathFromHere", flags)?.Invoke(battle, new[] { attacker });
                n++;
            }
            if (n > 0)
            {
                if (ArgInt("-agentMortarImpact", 0) == 1)
                {
                    var defenders = battle.GetType().GetProperty("Defenders").GetValue(battle) as System.Collections.IEnumerable;
                    object shooter = null;
                    foreach (object defender in defenders) { shooter = defender; break; }
                    if (shooter != null)
                    {
                        var projectileType = Type.GetType("Treeline.Sim.Projectile, Treeline.Sim");
                        object projectile = Activator.CreateInstance(projectileType);
                        object weapon = shooter.GetType().GetField("Def").GetValue(shooter);
                        float sx = (float)shooter.GetType().GetField("X").GetValue(shooter);
                        float sy = (float)shooter.GetType().GetField("Y").GetValue(shooter);
                        float ax = (float)firstAttacker.GetType().GetField("X").GetValue(firstAttacker);
                        float ay = (float)firstAttacker.GetType().GetField("Y").GetValue(firstAttacker);
                        float shotTime = (float)battle.GetType().GetProperty("RoundTime").GetValue(battle);
                        projectileType.GetField("Id").SetValue(projectile, -9000);
                        projectileType.GetField("Shooter").SetValue(projectile, shooter);
                        projectileType.GetField("Weapon").SetValue(projectile, weapon);
                        projectileType.GetField("X").SetValue(projectile, sx); projectileType.GetField("FromX").SetValue(projectile, sx);
                        projectileType.GetField("Y").SetValue(projectile, sy); projectileType.GetField("FromY").SetValue(projectile, sy);
                        projectileType.GetField("ToX").SetValue(projectile, ax - 2f);
                        projectileType.GetField("ToY").SetValue(projectile, ay + 2f);
                        projectileType.GetField("LaunchedAt").SetValue(projectile, shotTime);
                        projectileType.GetField("LandsAt").SetValue(projectile, shotTime + 0.8f);
                        projectileType.GetField("Damage").SetValue(projectile, weapon.GetType().GetField("Damage").GetValue(weapon));
                        var projectiles = (System.Collections.IList)battle.GetType().GetField("projectiles", flags).GetValue(battle);
                        projectiles.Add(projectile);
                        Debug.Log("[AgentTools] capture mortar projectile added");
                    }
                }
                groupSet = true; Debug.Log("[AgentTools] capture group: " + n);
            }
        }
        if (EditorApplication.timeSinceStartup - playStart < waitSeconds) return;
        int frames = Math.Max(1, ArgInt("-agentFrames", 1));
        double now = EditorApplication.timeSinceStartup;
        if (now < nextCapture) return;
        int code = 0;
        try
        {
            string output = Arg("-agentOut", "capture.png");
            if (frames > 1) output = Path.Combine(Path.GetDirectoryName(output) ?? "",
                Path.GetFileNameWithoutExtension(output) + "-" + captureFrame.ToString("D4") + ".png");
            Save(FindCamera(), output);
            captureFrame++;
            nextCapture = now + 1.0 / Math.Max(1, ArgInt("-agentFps", 10));
            if (captureFrame < frames) return;
        }
        catch (Exception e) { Debug.LogError("[AgentTools] " + e); code = 1; }
        EditorApplication.update -= PlayTick;
        EditorApplication.Exit(code);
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
        Rect oldRect = cam.rect;
        Vector3 oldPosition = cam.transform.position;
        float oldSize = cam.orthographicSize;
        if (ArgInt("-agentFixedFocus", 0) == 1)
        {
            cam.transform.position = new Vector3(-4f, -40f, oldPosition.z);
            cam.orthographicSize = 35f; cam.rect = new Rect(0, 0, 1, 1);
        }
        else if (ArgInt("-agentFollowRecruit", 0) == 1)
        {
            foreach (var sr in UnityEngine.Object.FindObjectsByType<SpriteRenderer>(FindObjectsSortMode.None))
            {
                Transform t = sr.transform.parent;
                if (t == null || !t.name.StartsWith("Unit recruit #", StringComparison.Ordinal)) continue;
                Vector3 point = t.position; point.z = oldPosition.z; cam.transform.position = point;
                cam.orthographicSize = 35f; cam.rect = new Rect(0, 0, 1, 1); break;
            }
        }
        var rt = new RenderTexture(w, h, 24);
        RenderTexture old = cam.targetTexture;
        cam.targetTexture = rt;
        cam.Render();
        RenderTexture.active = rt;
        var tex = new Texture2D(w, h, TextureFormat.RGB24, false);
        tex.ReadPixels(new Rect(0, 0, w, h), 0, 0);
        tex.Apply();
        cam.targetTexture = old;
        cam.rect = oldRect; cam.transform.position = oldPosition; cam.orthographicSize = oldSize;
        RenderTexture.active = null;
        string full = Path.GetFullPath(path);
        Directory.CreateDirectory(Path.GetDirectoryName(full));
        File.WriteAllBytes(full, tex.EncodeToPNG());
        UnityEngine.Object.DestroyImmediate(tex);
        rt.Release();
        Debug.Log("[AgentTools] saved " + full);
    }
}
