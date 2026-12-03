using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class VoxelSliceClip
{
    static double start = -1;
    static int frame;
    static RenderTexture target;
    static Texture2D texture;

    public static void Capture()
    {
        start = -1;
        frame = 0;
        Directory.CreateDirectory("build/voxel-frames");
        EditorSceneManager.OpenScene("Assets/Scenes/VoxelSlice.unity");
        EditorApplication.update += Tick;
        EditorApplication.EnterPlaymode();
    }

    static void Tick()
    {
        if (!EditorApplication.isPlaying || Camera.main == null || GameObject.Find("Attacker 0") == null) return;
        if (start < 0)
        {
            start = EditorApplication.timeSinceStartup;
            target = new RenderTexture(360, 640, 24);
            texture = new Texture2D(360, 640, TextureFormat.RGB24, false);
            var camera = Camera.main;
            camera.orthographicSize = 100;
            camera.transform.position = new Vector3(0, 170, -120);
        }
        if (EditorApplication.timeSinceStartup - start < frame * .2) return;
        var cam = Camera.main;
        var old = cam.targetTexture;
        cam.targetTexture = target;
        cam.Render();
        RenderTexture.active = target;
        texture.ReadPixels(new Rect(0, 0, 360, 640), 0, 0);
        texture.Apply();
        RenderTexture.active = null;
        cam.targetTexture = old;
        File.WriteAllBytes(string.Format("build/voxel-frames/{0:D3}.png", frame++), texture.EncodeToPNG());
        if (frame < 30) return;
        EditorApplication.update -= Tick;
        Debug.Log("[VoxelSliceClip] saved " + frame + " frames");
        EditorApplication.Exit(0);
    }
}
