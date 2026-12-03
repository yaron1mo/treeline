using System.IO;
using Treeline.Render.Voxel;
using UnityEditor;
using UnityEngine;

// Editor preview of the destructible voxel unit (Treeline > Art > Voxel Recruit).
// The voxel body, the hits and the drawing are in Treeline.Render.Voxel.VoxelUnit (pure C#), so the offline
// GIF tool (tools/art/voxel_demo.py) shows exactly the same result.
public sealed class VoxelRecruitPreview : EditorWindow
{
    const int W = 240, H = 220;
    static readonly string[] Sources =
    {
        "../docs/design/visual/approved/recruit/final/straight-ready-01.png",
        "../docs/design/visual/approved/armoured_recruit/v2/straight.png",
        "../docs/design/visual/approved/commander/straight.png",
    };
    static readonly string[] SourceNames = { "Recruit", "Fat armoured pig", "Commander" };

    VoxelUnit unit;
    uint[] sprite; int sw, sh;
    readonly uint[] buffer = new uint[W * H];
    readonly float[] depth = new float[W * H];
    readonly Color32[] pixels = new Color32[W * H];
    Texture2D frame;
    PreviewRenderUtility meshPreview;
    Material meshMaterial;
    bool showMesh;
    double last;
    float yaw = 20, pitch = 12, walk;
    int source, side = 1;
    string error;

    [MenuItem("Treeline/Art/Voxel Recruit")]
    static void Open() => GetWindow<VoxelRecruitPreview>("Voxel Recruit");

    void OnEnable()
    {
        frame = new Texture2D(W, H, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point };
        meshPreview = new PreviewRenderUtility();
        var shader = Shader.Find("Treeline/VoxelVertexColor");
        if (shader != null) meshMaterial = new Material(shader);
        Load();
    }

    void OnDisable()
    {
        if (frame) DestroyImmediate(frame);
        if (meshMaterial) DestroyImmediate(meshMaterial);
        if (meshPreview != null) meshPreview.Cleanup();
    }

    void Load()
    {
        error = null;
        string path = Path.GetFullPath(Path.Combine(Application.dataPath, "..", Sources[source]));
        if (!File.Exists(path)) { error = "Missing approved sprite: " + path; return; }
        var tex = new Texture2D(2, 2);
        tex.LoadImage(File.ReadAllBytes(path));
        sw = tex.width; sh = tex.height;
        var px = tex.GetPixels32();                 // Unity rows start at the bottom
        sprite = new uint[sw * sh];
        for (int y = 0; y < sh; y++)
            for (int x = 0; x < sw; x++)
            {
                var c = px[(sh - 1 - y) * sw + x];
                sprite[y * sw + x] = (uint)(c.r | c.g << 8 | c.b << 16 | c.a << 24);
            }
        DestroyImmediate(tex);
        Reset();
    }

    void Reset()
    {
        string name = source == 0 ? "recruit" : source == 1 ? "fat-pig" : null;
        string path = name == null ? null : Path.Combine(Application.dataPath, "Data/Voxel/" + name + ".json");
        unit = path != null && File.Exists(path) ? new VoxelUnit(File.ReadAllText(path), Random.Range(1, 9999)) : new VoxelUnit(sprite, sw, sh, Random.Range(1, 9999));
        last = EditorApplication.timeSinceStartup;
    }

    void Update()
    {
        if (unit == null) return;
        double now = EditorApplication.timeSinceStartup;
        float dt = Mathf.Min(0.05f, (float)(now - last));
        last = now; walk += dt * 18;
        unit.Step(dt);
        Repaint();
    }

    void OnGUI()
    {
        if (error != null) { EditorGUILayout.HelpBox(error, MessageType.Error); return; }
        int pick = EditorGUILayout.Popup("Unit", source, SourceNames);
        if (pick != source) { source = pick; Load(); }
        side = EditorGUILayout.Toggle("Shot from the left", side > 0) ? 1 : -1;
        GUILayout.BeginHorizontal();
        foreach (HitKind k in System.Enum.GetValues(typeof(HitKind)))
            if (GUILayout.Button(k.ToString())) unit.Hit(k, side);
        if (GUILayout.Button("Reset")) Reset();
        GUILayout.EndHorizontal();
        yaw = EditorGUILayout.Slider("Turn (yaw)", yaw, -90, 90);
        pitch = EditorGUILayout.Slider("Camera tilt", pitch, 0, 60);
        showMesh = EditorGUILayout.Toggle("Unity mesh", showMesh);
        Rect area = GUILayoutUtility.GetRect(1, 10000, 1, 10000);
        if (Event.current.type != EventType.Repaint) return;
        if (showMesh && meshMaterial != null)
        {
            Mesh mesh = VoxelMeshBuilder.Build(unit, walk);
            meshPreview.BeginPreview(area, GUIStyle.none);
            var camera = meshPreview.camera;
            camera.orthographic = true;
            camera.orthographicSize = 30;
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = new Color32(196, 178, 132, 255);
            Vector3 target = new Vector3(0, 18, 0);
            float a = yaw * Mathf.Deg2Rad, p = pitch * Mathf.Deg2Rad;
            camera.transform.position = target + new Vector3(-Mathf.Sin(a)*Mathf.Cos(p), Mathf.Sin(p), Mathf.Cos(a)*Mathf.Cos(p))*100;
            camera.transform.LookAt(target);
            meshPreview.DrawMesh(mesh, Matrix4x4.identity, meshMaterial, 0);
            meshPreview.Render();
            GUI.DrawTexture(area, meshPreview.EndPreview(), ScaleMode.ScaleToFit);
            DestroyImmediate(mesh);
            return;
        }
        for (int i = 0; i < buffer.Length; i++) { buffer[i] = 0xFF84B2C4; depth[i] = float.NegativeInfinity; }
        unit.Draw(buffer, depth, W, H, yaw, pitch, 2, walk);
        for (int y = 0; y < H; y++)
            for (int x = 0; x < W; x++)
            {
                uint c = buffer[y * W + x];
                pixels[(H - 1 - y) * W + x] = new Color32((byte)c, (byte)(c >> 8), (byte)(c >> 16), 255);
            }
        frame.SetPixels32(pixels); frame.Apply(false);
        GUI.DrawTexture(area, frame, ScaleMode.ScaleToFit);
    }
}
