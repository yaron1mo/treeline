using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Treeline.Render;

public static class DeathPreviewTools
{
    public static void CreateScene()
    {
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        var camera = new GameObject("Main Camera").AddComponent<Camera>();
        camera.tag = "MainCamera";
        camera.orthographic = true;
        camera.orthographicSize = 30f;
        camera.backgroundColor = new Color(0.42f, 0.48f, 0.29f);
        camera.clearFlags = CameraClearFlags.SolidColor;
        camera.transform.position = new Vector3(0f, 0f, -10f);
        new GameObject("DeathPreview").AddComponent<DeathPreview>();
        EditorSceneManager.SaveScene(scene, "Assets/Scenes/DeathPreview.unity");
        AssetDatabase.SaveAssets();
        EditorApplication.Exit(0);
    }
    static double captureStart, lastCapture;
    static int captureFrame;
    public static void Capture()
    {
        EditorSceneManager.OpenScene("Assets/Scenes/DeathPreview.unity");
        captureStart = -1;
        captureFrame = 0;
        EditorApplication.update += CaptureTick;
        EditorApplication.EnterPlaymode();
    }

    static void CaptureTick()
    {
        if (!EditorApplication.isPlaying) return;
        if (captureStart < 0) { captureStart = EditorApplication.timeSinceStartup; lastCapture = -1; }
        double elapsed = EditorApplication.timeSinceStartup - captureStart;
        if (elapsed < 0.5 || elapsed - lastCapture < 0.1) return;
        lastCapture = elapsed;
        var camera = Camera.main;
        if (camera == null) return;
        var target = RenderTexture.GetTemporary(960, 540, 24);
        var previous = camera.targetTexture;
        var active = RenderTexture.active;
        camera.targetTexture = target;
        camera.Render();
        RenderTexture.active = target;
        var image = new Texture2D(960, 540, TextureFormat.RGB24, false);
        image.ReadPixels(new Rect(0, 0, 960, 540), 0, 0);
        image.Apply();
        System.IO.Directory.CreateDirectory("../build/death-preview-frames");
        System.IO.File.WriteAllBytes("../build/death-preview-frames/frame-" + captureFrame.ToString("000") + ".png", image.EncodeToPNG());
        Object.DestroyImmediate(image);
        camera.targetTexture = previous;
        RenderTexture.active = active;
        RenderTexture.ReleaseTemporary(target);
        captureFrame++;
        if (elapsed >= 4.5)
        {
            EditorApplication.update -= CaptureTick;
            EditorApplication.Exit(0);
        }
    }
}

